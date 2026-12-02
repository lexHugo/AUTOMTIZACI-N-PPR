import io
import logging
import re
import unicodedata
from collections import defaultdict
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from sqlalchemy import func
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.domain.exceptions.domain_exceptions import DomainException
from app.infrastructure.models.datamart_models import (
    ArchivoCargadoModel,
    EgresoHospitalarioModel,
    ServicioHospitalarioModel,
)

logger = logging.getLogger(__name__)


class PPR1001EgresosService:
    """
    Servicio de ingesta (Excel/CSV) y cálculo consolidado de Egresos Hospitalarios.

    Responsabilidades:
    1. Lectura robusta de archivos Excel (.xlsx/.xls con motor Calamine/OpenPyXL) y CSV
       con detección automática de codificación, delimitador y fila de encabezados.
    2. Normalización y desduplicación por `cuenta_atencion` (1 egreso único por cuenta,
       evitando inflar conteos cuando un reporte nominal repite filas por diagnósticos/procedimientos).
    3. Persistencia idempotente por lotes en `servicios_hospitalarios`, `egresos_hospitalarios`
       y auditoría en `archivos_cargados`.
    4. Consulta agregada SQL directa por servicio y mes con continuidad cronológica (Alternativa B).
    """

    # Mapeo flexible de columnas esperadas hacia alias normalizados (sin tildes, minúsculas, '_')
    COLUMN_MAPPING: Dict[str, List[str]] = {
        "cuenta_atencion": [
            "cuenta_atencion", "cuenta_de_atencion", "nro_cuenta", "n_cuenta",
            "num_cuenta", "numero_cuenta", "id_cuenta_atencion", "id_cuenta",
            "cuenta", "codigo_atencion", "id_atencion", "nro_atencion",
        ],
        "id_episodio": [
            "id_episodio", "episodio", "nro_episodio", "codigo_episodio",
        ],
        # Servicio de egreso
        "codigo_servicio_egreso": [
            "id_servicio_egreso", "cod_servicio_egreso", "codigo_servicio_egreso",
            "cod_serv_egreso", "codigo_servicio", "cod_servicio", "id_servicio",
        ],
        "codigo_ups_egreso": [
            "codigo_ups_egreso", "cod_ups_egreso", "ups_egreso", "id_ups_egreso",
            "codigo_ups", "cod_ups", "id_ups", "ups",
        ],
        "nombre_servicio_egreso": [
            "servicio_egreso", "nombre_servicio_egreso", "desc_servicio_egreso",
            "servicio_de_egreso", "servicio_alta", "serv_egreso",
            "servicio_hospitalario", "nombre_servicio", "servicio",
        ],
        "nombre_especialidad_egreso": [
            "especialidad_egreso", "nombre_especialidad_egreso",
            "especialidad", "nombre_especialidad", "desc_especialidad",
        ],
        "nombre_departamento_egreso": [
            "departamento_egreso", "nombre_departamento_egreso",
            "departamento_hospitalario", "dpto_egreso",
            "nombre_departamento", "departamento", "dpto",
        ],
        # Servicio de ingreso (opcional)
        "codigo_servicio_ingreso": [
            "id_servicio_ingreso", "cod_servicio_ingreso",
            "codigo_servicio_ingreso", "cod_serv_ingreso",
        ],
        "codigo_ups_ingreso": [
            "codigo_ups_ingreso", "cod_ups_ingreso", "ups_ingreso", "id_ups_ingreso",
        ],
        "nombre_servicio_ingreso": [
            "servicio_ingreso", "nombre_servicio_ingreso",
            "desc_servicio_ingreso", "servicio_de_ingreso", "serv_ingreso",
        ],
        "nombre_especialidad_ingreso": [
            "especialidad_ingreso", "nombre_especialidad_ingreso",
        ],
        "nombre_departamento_ingreso": [
            "departamento_ingreso", "nombre_departamento_ingreso", "dpto_ingreso",
        ],
        # Fechas y detalles de alta
        "fecha_ingreso": [
            "fecha_ingreso", "f_ingreso", "fec_ingreso",
            "fecha_de_ingreso", "fecha_ing",
        ],
        "fecha_egreso": [
            "fecha_egreso", "f_egreso", "fec_egreso", "fecha_de_egreso",
            "fecha_alta", "f_alta", "fec_alta", "fecha_de_alta", "fecha_egr",
        ],
        "dias_estancia": [
            "dias_estancia", "dia_estancia", "estancia", "dias_hospitalizacion",
            "nro_dias_estancia", "dias_hosp", "dias_de_estancia",
        ],
        "condicion_alta": [
            "condicion_alta", "condicion_de_alta", "condicion_egreso",
            "condicion_de_egreso", "cond_alta", "cond_egreso", "condicion",
        ],
        "tipo_alta": [
            "tipo_alta", "tipo_de_alta", "tipo_egreso", "tipo_de_egreso",
        ],
        "tipo_gravedad": [
            "tipo_gravedad", "gravedad", "tipo_de_gravedad",
        ],
    }

    @staticmethod
    def _norm_header(col_name: Any) -> str:
        """Normaliza encabezados eliminando tildes, símbolos y espacios extra."""
        if col_name is None:
            return ""
        text = str(col_name).strip()
        text = unicodedata.normalize("NFKD", text)
        text = "".join(ch for ch in text if not unicodedata.combining(ch))
        text = text.lower()
        text = re.sub(r"[^a-z0-9]+", "_", text)
        return text.strip("_")

    @staticmethod
    def _clean_str(val: Any) -> str:
        if pd.isna(val) or val is None:
            return ""
        s = str(val).strip()
        if s.lower() == "nan":
            return ""
        if s.endswith(".0"):
            try:
                f = float(s)
                if f.is_integer():
                    return str(int(f))
            except ValueError:
                pass
        return s

    @classmethod
    def _clean_optional_str(cls, val: Any) -> Optional[str]:
        s = cls._clean_str(val)
        return s if s else None

    @staticmethod
    def _clean_optional_int(val: Any) -> Optional[int]:
        if pd.isna(val) or val is None or str(val).strip() == "":
            return None
        try:
            return int(float(str(val).strip().replace(",", ".")))
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _parse_date(val: Any) -> Optional[date]:
        if pd.isna(val) or val is None or str(val).strip() == "":
            return None
        if isinstance(val, datetime):
            return val.date()
        if isinstance(val, date):
            return val
        if isinstance(val, pd.Timestamp):
            return val.date()
        s = str(val).strip()
        # Intentar primero día/mes/año habitual en reportes MINSA/Perú, luego ISO
        for dayfirst in (True, False):
            parsed = pd.to_datetime(s, errors="coerce", dayfirst=dayfirst)
            if pd.notna(parsed):
                return parsed.date()
        return None

    @staticmethod
    def _detect_csv_params(file_content: bytes) -> Tuple[str, str]:
        encoding = "latin-1"
        head = ""
        for enc in ["utf-8-sig", "utf-8", "latin-1", "cp1252", "iso-8859-1"]:
            try:
                head = file_content[:16384].decode(enc)
                encoding = enc
                break
            except UnicodeDecodeError:
                continue
        if not head:
            head = file_content[:16384].decode("latin-1", errors="replace")

        lines = [ln for ln in head.splitlines() if ln.strip()]
        sample_line = lines[0] if lines else ""
        counts = {
            ";": sample_line.count(";"),
            ",": sample_line.count(","),
            "|": sample_line.count("|"),
            "\t": sample_line.count("\t"),
        }
        best_sep = max(counts, key=counts.get)
        if counts[best_sep] == 0:
            best_sep = ","
        return encoding, best_sep

    def _map_columns(self, raw_columns: List[Any]) -> Dict[str, Any]:
        """Mapea campos lógicos del dominio hacia el nombre original de la columna en el DataFrame."""
        norm_to_orig: Dict[str, Any] = {}
        for col in raw_columns:
            norm = self._norm_header(col)
            if norm and norm not in norm_to_orig:
                norm_to_orig[norm] = col

        mapped: Dict[str, Any] = {}
        for field_name, aliases in self.COLUMN_MAPPING.items():
            for alias in aliases:
                if alias in norm_to_orig:
                    mapped[field_name] = norm_to_orig[alias]
                    break
        return mapped

    def _detect_excel_header_row(self, file_content: bytes, engine: str) -> int:
        """
        Inspecciona las primeras 15 filas de un Excel para ubicar automáticamente la fila real
        de encabezados (soporta reportes institucionales con títulos en las filas superiores).
        """
        preview = pd.read_excel(
            io.BytesIO(file_content),
            header=None,
            nrows=15,
            dtype=str,
            engine=engine,
        )
        best_row = 0
        best_score = -1

        for idx, row in preview.iterrows():
            values = [v for v in row.tolist() if pd.notna(v) and str(v).strip() != ""]
            if not values:
                continue
            mapped = self._map_columns(values)
            score = len(mapped)
            if "cuenta_atencion" in mapped:
                score += 3
            if "fecha_egreso" in mapped:
                score += 3
            if score > best_score:
                best_score = score
                best_row = int(idx)

        return best_row if best_score >= 2 else 0

    def _read_dataframe(self, file_content: bytes, filename: str) -> Tuple[pd.DataFrame, Dict[str, Any], str]:
        """Lee Excel o CSV y retorna (df_renombrado, columnas_mapeadas, tipo_formato)."""
        is_excel = (
            file_content.startswith(b"PK\x03\x04")
            or file_content.startswith(b"\xd0\xcf\x11\xe0")
            or filename.lower().endswith((".xlsx", ".xls"))
        ) and not filename.lower().endswith(".csv")

        if is_excel:
            tipo_formato = "EGRESOS_EXCEL"
            df = None
            last_exc: Optional[Exception] = None
            for engine in ("calamine", "openpyxl"):
                try:
                    header_row = self._detect_excel_header_row(file_content, engine=engine)
                    df = pd.read_excel(
                        io.BytesIO(file_content),
                        header=header_row,
                        dtype=str,
                        engine=engine,
                    )
                    break
                except Exception as exc:
                    last_exc = exc
                    continue
            if df is None:
                raise DomainException(f"Error al leer el archivo Excel de egresos: {last_exc}")
        else:
            tipo_formato = "EGRESOS_CSV"
            try:
                enc, sep = self._detect_csv_params(file_content)
                df = pd.read_csv(
                    io.BytesIO(file_content),
                    dtype=str,
                    encoding=enc,
                    sep=sep,
                    low_memory=False,
                )
            except Exception as exc:
                raise DomainException(f"Error al leer el archivo CSV de egresos: {exc}")

        mapped = self._map_columns(list(df.columns))

        # Validar columnas mínimas obligatorias
        faltantes = []
        if "cuenta_atencion" not in mapped:
            faltantes.append("cuenta_atencion (ej: Cuenta_Atencion, Nro_Cuenta, Id_Atencion)")
        if "fecha_egreso" not in mapped:
            faltantes.append("fecha_egreso (ej: Fecha_Egreso, Fecha_Alta)")
        if not any(
            k in mapped
            for k in ("codigo_servicio_egreso", "nombre_servicio_egreso", "codigo_ups_egreso")
        ):
            faltantes.append(
                "servicio_egreso (ej: Servicio_Egreso, Codigo_Servicio_Egreso o Codigo_UPS)"
            )

        if faltantes:
            cols_detectadas = [str(c) for c in df.columns]
            raise DomainException(
                f"El archivo de egresos no contiene las columnas obligatorias: {', '.join(faltantes)}. "
                f"Columnas detectadas: {cols_detectadas}"
            )

        # Conservar únicamente las columnas mapeadas y renombrar a nombres internos
        cols_seleccionadas = list(dict.fromkeys(mapped.values()))
        df = df[cols_seleccionadas].copy()
        rename_map = {orig_col: field_name for field_name, orig_col in mapped.items()}
        # Si dos campos lógicos apuntaran a la misma columna (raro), asegurar extracción individual
        if len(rename_map) == len(mapped):
            df.rename(columns=rename_map, inplace=True)
        else:
            new_df = pd.DataFrame()
            for field_name, orig_col in mapped.items():
                new_df[field_name] = df[orig_col]
            df = new_df

        columnas_legibles = {k: str(v) for k, v in mapped.items()}
        return df, columnas_legibles, tipo_formato

    @classmethod
    def _build_service_code(
        cls,
        codigo_servicio: Optional[str],
        codigo_ups: Optional[str],
        nombre_servicio: Optional[str],
    ) -> Optional[str]:
        """Obtiene un código estable y único para la tabla `servicios_hospitalarios`."""
        if codigo_servicio:
            return codigo_servicio.upper()
        if codigo_ups:
            return codigo_ups.upper()
        if nombre_servicio:
            slug = cls._norm_header(nombre_servicio).upper()
            return f"SERV_{slug[:44]}" if slug else None
        return None

    def procesar_y_guardar_archivo(
        self,
        db: Session,
        file_content: bytes,
        nombre_archivo: str,
        usuario: str = "estadistica",
    ) -> Dict[str, Any]:
        """
        Procesa el archivo Excel/CSV de egresos hospitalarios y puebla de forma idempotente
        las tablas `archivos_cargados`, `servicios_hospitalarios` y `egresos_hospitalarios`.
        """
        df, columnas_mapeadas, tipo_formato = self._read_dataframe(file_content, nombre_archivo)
        total_filas_archivo = len(df)

        if df.empty:
            return {
                "mensaje": "El archivo de egresos no contiene filas de datos.",
                "nombre_archivo": nombre_archivo,
                "total_filas_archivo": 0,
                "servicios_procesados": 0,
                "egresos_unicos_archivo": 0,
                "egresos_insertados": 0,
                "filas_omitidas": 0,
                "meses_detectados": [],
                "columnas_mapeadas": columnas_mapeadas,
            }

        servicios_dict: Dict[str, Dict[str, Any]] = {}
        egresos_dict: Dict[str, Dict[str, Any]] = {}
        filas_omitidas = 0

        for row in df.to_dict("records"):
            cuenta = self._clean_str(row.get("cuenta_atencion"))
            fecha_egreso = self._parse_date(row.get("fecha_egreso"))

            if not cuenta or not fecha_egreso:
                filas_omitidas += 1
                continue

            # Servicio de egreso (obligatorio)
            cod_serv_egr_raw = self._clean_optional_str(row.get("codigo_servicio_egreso"))
            cod_ups_egr = self._clean_optional_str(row.get("codigo_ups_egreso"))
            nom_serv_egr = self._clean_optional_str(row.get("nombre_servicio_egreso"))
            nom_esp_egr = self._clean_optional_str(row.get("nombre_especialidad_egreso"))
            nom_dpto_egr = self._clean_optional_str(row.get("nombre_departamento_egreso"))

            cod_serv_egr = self._build_service_code(cod_serv_egr_raw, cod_ups_egr, nom_serv_egr)
            if not cod_serv_egr:
                filas_omitidas += 1
                continue

            if cod_serv_egr not in servicios_dict:
                servicios_dict[cod_serv_egr] = {
                    "codigo_servicio": cod_serv_egr,
                    "codigo_ups": cod_ups_egr,
                    "nombre_servicio": nom_serv_egr or f"Servicio {cod_serv_egr}",
                    "nombre_especialidad": nom_esp_egr,
                    "nombre_departamento": nom_dpto_egr,
                }
            else:
                # Enriquecer campos faltantes si otra fila los trae completos
                existing = servicios_dict[cod_serv_egr]
                if not existing["codigo_ups"] and cod_ups_egr:
                    existing["codigo_ups"] = cod_ups_egr
                if existing["nombre_servicio"].startswith("Servicio ") and nom_serv_egr:
                    existing["nombre_servicio"] = nom_serv_egr
                if not existing["nombre_especialidad"] and nom_esp_egr:
                    existing["nombre_especialidad"] = nom_esp_egr
                if not existing["nombre_departamento"] and nom_dpto_egr:
                    existing["nombre_departamento"] = nom_dpto_egr

            # Servicio de ingreso (opcional)
            cod_serv_ing_raw = self._clean_optional_str(row.get("codigo_servicio_ingreso"))
            cod_ups_ing = self._clean_optional_str(row.get("codigo_ups_ingreso"))
            nom_serv_ing = self._clean_optional_str(row.get("nombre_servicio_ingreso"))
            nom_esp_ing = self._clean_optional_str(row.get("nombre_especialidad_ingreso"))
            nom_dpto_ing = self._clean_optional_str(row.get("nombre_departamento_ingreso"))

            cod_serv_ing = self._build_service_code(cod_serv_ing_raw, cod_ups_ing, nom_serv_ing)
            if cod_serv_ing and cod_serv_ing not in servicios_dict:
                servicios_dict[cod_serv_ing] = {
                    "codigo_servicio": cod_serv_ing,
                    "codigo_ups": cod_ups_ing,
                    "nombre_servicio": nom_serv_ing or f"Servicio {cod_serv_ing}",
                    "nombre_especialidad": nom_esp_ing,
                    "nombre_departamento": nom_dpto_ing,
                }

            # Desduplicar por cuenta_atencion (1 egreso único por cuenta hospitalaria)
            if cuenta in egresos_dict:
                continue

            fecha_ingreso = self._parse_date(row.get("fecha_ingreso"))
            dias_estancia = self._clean_optional_int(row.get("dias_estancia"))
            if dias_estancia is None and fecha_ingreso and fecha_egreso:
                dias_estancia = max(0, (fecha_egreso - fecha_ingreso).days)

            egresos_dict[cuenta] = {
                "cuenta_atencion": cuenta,
                "id_episodio": self._clean_optional_str(row.get("id_episodio")),
                "cod_servicio_ingreso": cod_serv_ing,
                "cod_servicio_egreso": cod_serv_egr,
                "fecha_ingreso": fecha_ingreso,
                "fecha_egreso": fecha_egreso,
                "mes_periodo": fecha_egreso.strftime("%Y-%m"),
                "dias_estancia": dias_estancia if dias_estancia is not None else 0,
                "condicion_alta": self._clean_optional_str(row.get("condicion_alta")),
                "tipo_alta": self._clean_optional_str(row.get("tipo_alta")),
                "tipo_gravedad": self._clean_optional_str(row.get("tipo_gravedad")),
            }

        if not egresos_dict:
            raise DomainException(
                "No se encontraron registros válidos de egresos (verifica que existan valores válidos "
                "en cuenta de atención, fecha de egreso y servicio de egreso)."
            )

        meses_detectados = sorted({e["mes_periodo"] for e in egresos_dict.values()})

        try:
            # 1. Auditoría de archivo en `archivos_cargados`
            archivo = ArchivoCargadoModel(
                nombre_archivo=nombre_archivo,
                tipo_formato=tipo_formato,
                fecha_carga=datetime.utcnow(),
                total_filas=total_filas_archivo,
                meses_detectados=", ".join(meses_detectados),
                usuario_responsable=usuario,
                estado="CONSOLIDADO",
            )
            db.add(archivo)
            db.flush()

            # 2. Upsert de servicios hospitalarios
            BATCH_SIZE = 1000
            servicios_list = list(servicios_dict.values())
            for i in range(0, len(servicios_list), BATCH_SIZE):
                batch = servicios_list[i : i + BATCH_SIZE]
                stmt_serv = sqlite_insert(ServicioHospitalarioModel).values(batch)
                stmt_serv = stmt_serv.on_conflict_do_update(
                    index_elements=["codigo_servicio"],
                    set_={
                        "codigo_ups": func.coalesce(
                            stmt_serv.excluded.codigo_ups,
                            ServicioHospitalarioModel.codigo_ups,
                        ),
                        "nombre_servicio": stmt_serv.excluded.nombre_servicio,
                        "nombre_especialidad": func.coalesce(
                            stmt_serv.excluded.nombre_especialidad,
                            ServicioHospitalarioModel.nombre_especialidad,
                        ),
                        "nombre_departamento": func.coalesce(
                            stmt_serv.excluded.nombre_departamento,
                            ServicioHospitalarioModel.nombre_departamento,
                        ),
                    },
                )
                db.execute(stmt_serv)

            db.flush()

            # Obtener mapa codigo_servicio -> id
            codigos_requeridos = list(servicios_dict.keys())
            mapa_servicios: Dict[str, int] = {}
            for i in range(0, len(codigos_requeridos), 500):
                chunk = codigos_requeridos[i : i + 500]
                rows_serv = (
                    db.query(
                        ServicioHospitalarioModel.codigo_servicio,
                        ServicioHospitalarioModel.id,
                    )
                    .filter(ServicioHospitalarioModel.codigo_servicio.in_(chunk))
                    .all()
                )
                for cod, sid in rows_serv:
                    mapa_servicios[cod] = sid

            # 3. Inserción idempotente por lotes en `egresos_hospitalarios`
            egresos_to_insert = []
            for e in egresos_dict.values():
                id_serv_egr = mapa_servicios.get(e["cod_servicio_egreso"])
                if not id_serv_egr:
                    continue
                id_serv_ing = (
                    mapa_servicios.get(e["cod_servicio_ingreso"])
                    if e["cod_servicio_ingreso"]
                    else None
                )
                egresos_to_insert.append(
                    {
                        "cuenta_atencion": e["cuenta_atencion"],
                        "id_episodio": e["id_episodio"],
                        "id_archivo": archivo.id,
                        "id_servicio_ingreso": id_serv_ing,
                        "id_servicio_egreso": id_serv_egr,
                        "fecha_ingreso": e["fecha_ingreso"],
                        "fecha_egreso": e["fecha_egreso"],
                        "mes_periodo": e["mes_periodo"],
                        "dias_estancia": e["dias_estancia"],
                        "condicion_alta": e["condicion_alta"],
                        "tipo_alta": e["tipo_alta"],
                        "tipo_gravedad": e["tipo_gravedad"],
                    }
                )

            egresos_insertados = 0
            for i in range(0, len(egresos_to_insert), BATCH_SIZE):
                batch = egresos_to_insert[i : i + BATCH_SIZE]
                stmt_egr = sqlite_insert(EgresoHospitalarioModel).values(batch)
                stmt_egr = stmt_egr.on_conflict_do_nothing(
                    index_elements=["cuenta_atencion"]
                )
                result = db.execute(stmt_egr)
                if result.rowcount is not None and result.rowcount > 0:
                    egresos_insertados += result.rowcount

            db.commit()
        except Exception as exc:
            db.rollback()
            logger.error(f"Error al persistir egresos hospitalarios: {exc}")
            raise DomainException(f"Error al guardar egresos hospitalarios en BD: {exc}")

        logger.info(
            f"Egresos cargados: archivo={nombre_archivo} | servicios={len(servicios_list)} | "
            f"unicos={len(egresos_to_insert)} | nuevos={egresos_insertados}"
        )

        return {
            "mensaje": (
                f"Egresos hospitalarios procesados con éxito: {egresos_insertados} nuevos egresos "
                f"registrados ({len(egresos_to_insert)} cuentas únicas en el archivo)."
            ),
            "archivo_id": archivo.id,
            "nombre_archivo": nombre_archivo,
            "total_filas_archivo": total_filas_archivo,
            "servicios_procesados": len(servicios_list),
            "egresos_unicos_archivo": len(egresos_to_insert),
            "egresos_insertados": egresos_insertados,
            "filas_omitidas": filas_omitidas,
            "meses_detectados": meses_detectados,
            "columnas_mapeadas": columnas_mapeadas,
        }

    @staticmethod
    def _generar_rango_meses_continuo(meses_con_datos: List[str]) -> List[str]:
        """Genera la secuencia continua YYYY-MM entre el mes mínimo y máximo (Alternativa B)."""
        periodos_validos = []
        for m in meses_con_datos:
            try:
                parts = m.split("-")
                if len(parts) == 2:
                    y, m_int = int(parts[0]), int(parts[1])
                    if 1 <= m_int <= 12:
                        periodos_validos.append((y, m_int))
            except (ValueError, TypeError):
                continue

        if not periodos_validos:
            return sorted(meses_con_datos)

        periodos_validos.sort()
        min_y, min_m = periodos_validos[0]
        max_y, max_m = periodos_validos[-1]

        meses_continuos = []
        curr_y, curr_m = min_y, min_m
        while (curr_y < max_y) or (curr_y == max_y and curr_m <= max_m):
            meses_continuos.append(f"{curr_y:04d}-{curr_m:02d}")
            curr_m += 1
            if curr_m > 12:
                curr_m = 1
                curr_y += 1

        return meses_continuos

    UPS_NEONATOLOGIA_EGRESOS = {"303707", "300707", "304202"}
    UPS_PEDIATRIA_EGRESOS = {
        "303701", "303703", "300704", "300706", "300708", "300709", "300705",
        "300710", "300712", "304002", "304103", "300701", "300703", "303704",
        "303705", "303706", "303708", "303709", "303710", "303712", "304201",
    }
    CODIGOS_SERVICIO_EXCLUIDOS_NEONATOLOGIA = {"NEOB"}

    @classmethod
    def _clasificar_servicio_egreso(
        cls,
        codigo_servicio: Optional[str],
        codigo_ups: Optional[str],
        nombre_servicio: Optional[str],
        nombre_especialidad: Optional[str],
        nombre_departamento: Optional[str],
    ) -> Optional[str]:
        """
        Clasifica un servicio hospitalario en 'NEONATOLOGIA' o 'PEDIATRIA'.
        Excluye el código de servicio 'NEOB' únicamente del cálculo de Neonatología;
        Pediatría mantiene sus reglas sin cambios.
        """
        cod_serv = (codigo_servicio or "").strip().upper()
        ups = (codigo_ups or "").strip()
        texto_serv = cls._norm_header(f"{nombre_servicio or ''} {nombre_especialidad or ''}").upper()
        texto_dpto = cls._norm_header(nombre_departamento or "").upper()

        if cod_serv not in cls.CODIGOS_SERVICIO_EXCLUIDOS_NEONATOLOGIA and (
            ups in cls.UPS_NEONATOLOGIA_EGRESOS or "NEONAT" in texto_serv or "UCIN" in texto_serv
        ):
            return "NEONATOLOGIA"

        if (
            ups in cls.UPS_PEDIATRIA_EGRESOS
            or "PEDIATR" in texto_serv
            or "PEDIATR" in texto_dpto
        ):
            return "PEDIATRIA"

        return None

    def obtener_cuadro_egresos(
        self,
        db: Session,
        anio: Optional[int] = None,
        condicion_alta: Optional[str] = None,
        departamento: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Ejecuta una agregación SQL directa de la cantidad de egresos hospitalarios
        únicamente para los servicios de Pediatría y Neonatología, mes a mes
        (excluyendo el código de servicio 'NEOB' únicamente en Neonatología).
        """
        query = (
            db.query(
                ServicioHospitalarioModel.codigo_servicio,
                ServicioHospitalarioModel.codigo_ups,
                ServicioHospitalarioModel.nombre_servicio,
                ServicioHospitalarioModel.nombre_especialidad,
                ServicioHospitalarioModel.nombre_departamento,
                EgresoHospitalarioModel.mes_periodo,
                func.count(EgresoHospitalarioModel.id).label("total"),
            )
            .join(
                ServicioHospitalarioModel,
                EgresoHospitalarioModel.id_servicio_egreso == ServicioHospitalarioModel.id,
            )
        )

        if anio:
            query = query.filter(EgresoHospitalarioModel.mes_periodo.like(f"{anio}-%"))

        if condicion_alta and condicion_alta.strip().lower() not in ("todos", "all", ""):
            patron_cond = f"%{condicion_alta.strip().upper()}%"
            query = query.filter(func.upper(EgresoHospitalarioModel.condicion_alta).like(patron_cond))

        if departamento and departamento.strip().lower() not in ("todos", "all", ""):
            patron_dpto = f"%{departamento.strip().upper()}%"
            query = query.filter(func.upper(ServicioHospitalarioModel.nombre_departamento).like(patron_dpto))

        rows = (
            query.group_by(
                ServicioHospitalarioModel.codigo_servicio,
                ServicioHospitalarioModel.codigo_ups,
                ServicioHospitalarioModel.nombre_servicio,
                ServicioHospitalarioModel.nombre_especialidad,
                ServicioHospitalarioModel.nombre_departamento,
                EgresoHospitalarioModel.mes_periodo,
            )
            .all()
        )

        conteo_servicio_mes: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        meses_con_datos = set()

        for cod_serv, cod_ups, nom_serv, nom_esp, nom_dpto, mes, total in rows:
            s_key = self._clasificar_servicio_egreso(cod_serv, cod_ups, nom_serv, nom_esp, nom_dpto)
            if not s_key:
                continue
            conteo_servicio_mes[s_key][mes] += int(total)
            if mes and mes != "Sin fecha":
                meses_con_datos.add(mes)

        if not meses_con_datos:
            return {
                "filtros_aplicados": {
                    "anio": anio,
                    "condicion_alta": condicion_alta,
                    "departamento": departamento,
                },
                "resumen_kpi": {
                    "total_egresos": 0,
                },
                "meses": [],
                "meses_faltantes": [],
                "filas": [],
                "totales_por_mes": {},
                "gran_total": 0,
            }

        meses_continuos = self._generar_rango_meses_continuo(list(meses_con_datos))
        meses_faltantes = [m for m in meses_continuos if m not in meses_con_datos]

        servicios_definidos = [
            {
                "servicio_key": "PEDIATRIA",
                "codigo_servicio": "PEDIATRÍA",
                "codigo_ups": "PEDIATRÍA",
                "nombre_servicio": "Pediatría",
            },
            {
                "servicio_key": "NEONATOLOGIA",
                "codigo_servicio": "NEONATOLOGÍA",
                "codigo_ups": "303707",
                "nombre_servicio": "Neonatología",
            },
        ]

        filas = []
        totales_por_mes = {m: 0 for m in meses_continuos}
        gran_total = 0

        for serv in servicios_definidos:
            s_key = serv["servicio_key"]
            datos_meses = {}
            total_serv = 0

            for m in meses_continuos:
                cant = conteo_servicio_mes[s_key].get(m, 0)
                datos_meses[m] = cant
                total_serv += cant
                totales_por_mes[m] += cant

            gran_total += total_serv

            filas.append(
                {
                    "codigo_servicio": serv["codigo_servicio"],
                    "codigo_ups": serv["codigo_ups"],
                    "nombre_servicio": serv["nombre_servicio"],
                    "mensual": datos_meses,
                    "total_acumulado": total_serv,
                }
            )

        return {
            "filtros_aplicados": {
                "anio": anio,
                "condicion_alta": condicion_alta,
                "departamento": departamento,
            },
            "resumen_kpi": {
                "total_egresos": gran_total,
            },
            "meses": meses_continuos,
            "meses_faltantes": meses_faltantes,
            "filas": filas,
            "totales_por_mes": totales_por_mes,
            "gran_total": gran_total,
        }
