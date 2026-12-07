import json
import logging
import os
import tempfile
from dataclasses import asdict
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple

from app.application.dtos.indicadores_dto import (
    IndicadorDTO,
    IndicadorPediatriaDTO,
    IndicadorVacunasDTO,
    ResumenPeriodoDTO,
)
from app.infrastructure.config.settings import settings

logger = logging.getLogger(__name__)


class AcumuladoCacheService:
    """
    Caché de doble nivel (RAM + disco compartido) para el resultado de /api/v1/ppr1001/acumulado.

    Características:
    - Nivel 1 (RAM): respuesta en < 1 ms dentro del mismo worker.
    - Nivel 2 (Archivo JSON con escritura atómica): compartido entre múltiples workers (--workers 2).
    - Auto-invalidación por firma del archivo SQLite (mtime_ns + tamaño): detecta automáticamente
      cargas desde otro worker o reemplazos directos del archivo .db por scp.
    """

    CACHE_VERSION = "v1"

    def __init__(self, cache_path: Optional[Path] = None):
        self._lock = Lock()
        self._memory_cache: Dict[str, Tuple[str, IndicadorDTO]] = {}
        if cache_path is not None:
            self._cache_path = cache_path
        else:
            db_path = Path(settings.SQLITE_DB_PATH).resolve()
            self._cache_path = db_path.parent / ".cache_acumulado_ppr1001.json"

    @staticmethod
    def _build_key(meses: Optional[List[str]] = None, anio: Optional[int] = None) -> str:
        meses_key = ",".join(sorted(meses)) if meses else "all"
        anio_key = str(anio) if anio is not None else "all"
        return f"meses={meses_key}|anio={anio_key}"

    def _get_db_signature(self) -> str:
        """
        Obtiene una firma liviana del estado actual de la base de datos y los servicios de cálculo.
        Para SQLite lee mtime_ns y tamaño del archivo .db (y -wal si existe) + servicios de fórmulas en < 0.2 ms.
        """
        services_dir = Path(__file__).resolve().parent
        formula_files = (
            services_dir / "ppr1001_vacunas.py",
            services_dir / "ppr1001_pediatria.py",
        )

        if settings.DB_TYPE.lower() != "sqlite":
            candidates = formula_files
            parts = ["non-sqlite", self.CACHE_VERSION]
        else:
            db_path = Path(settings.SQLITE_DB_PATH).resolve()
            candidates = (db_path, Path(f"{db_path}-wal"), *formula_files)
            parts = [self.CACHE_VERSION]

        for candidate in candidates:
            try:
                st = candidate.stat()
                parts.append(f"{candidate.name}:{st.st_mtime_ns}:{st.st_size}")
            except FileNotFoundError:
                parts.append(f"{candidate.name}:missing")
        return "|".join(parts)

    @staticmethod
    def _dto_to_dict(dto: IndicadorDTO) -> Dict[str, Any]:
        return asdict(dto)

    @staticmethod
    def _dict_to_dto(data: Dict[str, Any]) -> IndicadorDTO:
        inm = IndicadorVacunasDTO(**data.get("inmunizaciones", {}))
        ped = IndicadorPediatriaDTO(**data.get("pediatria", {}))
        mensual_raw = data.get("mensual", {})
        mensual = {
            mes: ResumenPeriodoDTO(
                inmunizaciones=IndicadorVacunasDTO(**periodo.get("inmunizaciones", {})),
                pediatria=IndicadorPediatriaDTO(**periodo.get("pediatria", {})),
            )
            for mes, periodo in mensual_raw.items()
        }
        return IndicadorDTO(
            inmunizaciones=inm,
            pediatria=ped,
            mensual=mensual,
            meses=list(data.get("meses", [])),
            meses_faltantes=list(data.get("meses_faltantes", [])),
        )

    def _read_disk_store(self) -> Dict[str, Any]:
        if not self._cache_path.exists():
            return {}
        try:
            raw = self._cache_path.read_text(encoding="utf-8")
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else {}
        except Exception as exc:
            logger.warning(f"No se pudo leer caché en disco ({self._cache_path}): {exc}")
            return {}

    def _write_disk_store(self, store: Dict[str, Any]) -> None:
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp_name = tempfile.mkstemp(
                prefix=".cache_ppr_",
                suffix=".tmp",
                dir=str(self._cache_path.parent),
            )
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                    json.dump(store, tmp_file, ensure_ascii=False)
                os.replace(tmp_name, self._cache_path)
            except Exception:
                if os.path.exists(tmp_name):
                    os.unlink(tmp_name)
                raise
        except Exception as exc:
            logger.warning(f"No se pudo persistir caché en disco ({self._cache_path}): {exc}")

    def get(
        self,
        meses: Optional[List[str]] = None,
        anio: Optional[int] = None,
    ) -> Optional[IndicadorDTO]:
        key = self._build_key(meses=meses, anio=anio)
        signature = self._get_db_signature()

        with self._lock:
            mem_entry = self._memory_cache.get(key)
            if mem_entry and mem_entry[0] == signature:
                return mem_entry[1]

            disk_store = self._read_disk_store()
            if disk_store.get("signature") == signature:
                entries = disk_store.get("entries", {})
                if key in entries:
                    try:
                        dto = self._dict_to_dto(entries[key])
                        self._memory_cache[key] = (signature, dto)
                        return dto
                    except Exception as exc:
                        logger.warning(f"Caché en disco corrupta para clave {key}: {exc}")

        return None

    def set(
        self,
        dto: IndicadorDTO,
        meses: Optional[List[str]] = None,
        anio: Optional[int] = None,
    ) -> None:
        key = self._build_key(meses=meses, anio=anio)
        signature = self._get_db_signature()

        with self._lock:
            self._memory_cache[key] = (signature, dto)
            disk_store = self._read_disk_store()
            if disk_store.get("signature") != signature:
                disk_store = {"signature": signature, "entries": {}}
            disk_store.setdefault("entries", {})[key] = self._dto_to_dict(dto)
            self._write_disk_store(disk_store)

    def invalidar(self) -> None:
        """Limpia el caché en memoria y elimina el archivo compartido en disco."""
        with self._lock:
            self._memory_cache.clear()
            try:
                if self._cache_path.exists():
                    self._cache_path.unlink()
            except Exception as exc:
                logger.warning(f"No se pudo eliminar archivo de caché ({self._cache_path}): {exc}")


# Instancia compartida por la aplicación
acumulado_cache = AcumuladoCacheService()
