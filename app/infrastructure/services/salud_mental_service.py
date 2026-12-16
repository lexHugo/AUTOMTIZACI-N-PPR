from collections import defaultdict
from typing import Any, Callable, Dict, List, Optional, Set


class SaludMentalService:
    """
    Servicio de lógica de negocio para el módulo de Salud Mental.
    Define las UPS, Actividades Operativas (AO), códigos CIE-10 y reglas
    particulares de edad por cada AO, sin acoplarse a la base de datos.
    """

    UPS_SALUD_MENTAL: Set[str] = {"303802", "303805", "303901"}

    # Única fuente de verdad de AOs de Salud Mental.
    # Cada AO puede definir opcionalmente `validador_edad` (recibe edad en años float)
    # y `criterio_edad` (texto descriptivo). Si se omite, aplica a todas las edades.
    AO_CONFIG: List[Dict[str, Any]] = [
        {
            "codigo": "60613",
            "titulo": "Atención en Salud Mental (AO 60613)",
            "codigos_cie": ["T742", "T748", "Y05"],
            "criterio_edad": None,
            "validador_edad": lambda e: e > 18,
        },
        
        {
            "codigo": "60614",
            "titulo": "Atención en Salud Mental (AO 60614)",
            "codigos_cie": ["T740", "T741", "T742", "T743", "T748", "T749", "Y04", "Y05", "Y06", "Y07", "Y08"],
            "criterio_edad": None,
            "validador_edad": lambda e: e < 18,
        },
        
        {
            "codigo": "70612",
            "titulo": "Atención en Salud Mental (AO 70612)",
            "codigos_cie": ["T740", "T741", "T742", "T743", "T748", "T749", "Y06", "Y070", "Y078"],
            "criterio_edad": None,
            "validador_edad": lambda e: e > 18,
        },
        
        {
            "codigo": "70615",
            "titulo": "Atención en Salud Mental (AO 70615)",
            "codigos_cie": ["T742", "T748", "Y05"],
            "criterio_edad": None,
            "validador_edad": lambda e: e < 18,
        },
        
        {
            "codigo": "70616",
            "titulo": "Atención en Salud Mental (AO 70616)",
            "codigos_cie": ["F840", "F841", "F845", "F848", "F849"],
            "criterio_edad": None,
            "validador_edad": lambda e: e < 18,
        },
        
        {
            "codigo": "5005927",
            "titulo": "Atención en Salud Mental (AO 5005927)",
            "codigos_cie": [],
            "rangos_cie": [("F50", "F59"), ("F80", "F83"), ("F90", "F98")],
            "criterio_edad": None,
            "validador_edad": lambda e: e < 18,
        },
        
        {
            "codigo": "70611",
            "titulo": "Atención en Salud Mental (AO 70611)",
            "codigos_cie": [],
            "rangos_cie": [("F40", "F48")],
            "criterio_edad": None,
            "validador_edad": lambda e: e > 18,
        },
        
        {
            "codigo": "5005190",
            "titulo": "Atención en Salud Mental (AO 5005190)",
            "codigos_cie": ["F380", "F381", "F388"],
            "rangos_cie": [("F31", "F34")],
            "criterio_edad": None,
            "validador_edad": lambda e: e > 18,
        },

        {
            "codigo": "70629",
            "titulo": "Atención en Salud Mental (AO 70629)",
            "codigos_cie": [],
            "rangos_cie": [("F00", "F09")],
            "ups_extra": {"301502"},
            "criterio_edad": None,
            "validador_edad": lambda e: e > 60
        },
        
        {
            "codigo": "5005195",
            "titulo": "Atención en Salud Mental (AO 5005195)",
            "codigos_cie": ["F312", "F315", "F060", "F061", "F062", "F531", "F105", "F115", "F125", "F135", "F145", "F155", "F165", "F175", "F185"],
            "rangos_cie": [("F20", "F29")],
            "criterio_edad": None,
            "validador_edad": None
        },
        
        {
            "codigo": "70618",
            "titulo": "Atención en Salud Mental (AO 70618)",
            "codigos_cie": ["F100"],
            "rangos_cie": [],
            "criterio_edad": None,
            "validador_edad": None
        },        
    ]

    @staticmethod
    def edad_en_anios(edad: int, tipo_edad: str) -> float:
        """Convierte edad + tipo_edad ('A', 'M', 'D') a años decimales."""
        tipo = (tipo_edad or "A").strip().upper()
        if tipo == "A":
            return float(edad)
        if tipo == "M":
            return float(edad) / 12.0
        if tipo == "D":
            return float(edad) / 365.0
        return float(edad)

    @staticmethod
    def expandir_rangos_a_prefijos(rangos_cie: List[tuple]) -> List[str]:
        """Convierte pares de rangos como ('F50', 'F59') en prefijos ['F50', ..., 'F59']."""
        prefijos: List[str] = []
        for inicio, fin in rangos_cie or []:
            ini_s = inicio.strip().upper()
            fin_s = fin.strip().upper()
            if len(ini_s) >= 2 and len(fin_s) >= 2 and ini_s[0] == fin_s[0] and ini_s[1:].isdigit() and fin_s[1:].isdigit():
                letra = ini_s[0]
                ancho = len(ini_s) - 1
                num_ini = int(ini_s[1:])
                num_fin = int(fin_s[1:])
                for n in range(num_ini, num_fin + 1):
                    prefijos.append(f"{letra}{n:0{ancho}d}")
        return prefijos

    def obtener_todos_codigos_cie(self) -> Set[str]:
        """Retorna la unión normalizada de todos los códigos CIE-10 puntuales configurados."""
        return {
            c.strip().upper()
            for ao in self.AO_CONFIG
            for c in ao.get("codigos_cie", [])
        }

    def obtener_todos_prefijos_cie(self) -> Set[str]:
        """Retorna todos los prefijos expandidos desde `rangos_cie` en AO_CONFIG."""
        prefijos: Set[str] = set()
        for ao in self.AO_CONFIG:
            prefijos.update(self.expandir_rangos_a_prefijos(ao.get("rangos_cie", [])))
        return prefijos

    def obtener_todas_ups(self) -> Set[str]:
        """Retorna la unión de UPS_SALUD_MENTAL con cualquier `ups_extra` configurada por AO."""
        ups = set(self.UPS_SALUD_MENTAL)
        for ao in self.AO_CONFIG:
            ups.update(ao.get("ups_extra", ()))
        return ups

    @staticmethod
    def generar_rango_meses_continuo(meses_con_datos: Set[str]) -> List[str]:
        if not meses_con_datos:
            return []
        ordenados = sorted(meses_con_datos)
        anio_ini, mes_ini = map(int, ordenados[0].split("-"))
        anio_fin, mes_fin = map(int, ordenados[-1].split("-"))

        resultado: List[str] = []
        a, m = anio_ini, mes_ini
        while (a, m) <= (anio_fin, mes_fin):
            resultado.append(f"{a:04d}-{m:02d}")
            m += 1
            if m > 12:
                m = 1
                a += 1
        return resultado

    def construir_cuadro_salud_mental(
        self,
        meses_con_datos: Set[str],
        items_salud_mental: List[Dict[str, Any]],
        descripciones_cie: Dict[str, str],
    ) -> Dict[str, Any]:
        """
        Aplica las reglas de negocio (código CIE-10 y edad) de cada AO sobre los ítems
        recuperados y ensambla el cuadro mensual.
        """
        meses = self.generar_rango_meses_continuo(meses_con_datos)
        meses_faltantes = [m for m in meses if m not in meses_con_datos]

        # Pre-calcular edad en años una sola vez por ítem
        items_norm = [
            {
                "mes": item["mes_periodo"],
                "id_ups": (item.get("id_ups") or "").strip(),
                "codigo": item["codigo_item"].strip().upper(),
                "edad_anios": self.edad_en_anios(item.get("edad", 0), item.get("tipo_edad", "A")),
            }
            for item in items_salud_mental
        ]

        actividades = []
        for ao in self.AO_CONFIG:
            codigos_ao = [c.strip().upper() for c in ao.get("codigos_cie", [])]
            codigos_ao_set = set(codigos_ao)
            prefijos_ao = tuple(self.expandir_rangos_a_prefijos(ao.get("rangos_cie", [])))
            ups_ao = self.UPS_SALUD_MENTAL | set(ao.get("ups_extra", ()))
            validador_edad: Optional[Callable[[float], bool]] = ao.get("validador_edad")

            conteos_ao: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
            codigos_encontrados: Set[str] = set()
            for it in items_norm:
                if it["id_ups"] and it["id_ups"] not in ups_ao:
                    continue
                cod = it["codigo"]
                coincide_codigo = cod in codigos_ao_set or (
                    bool(prefijos_ao) and cod.startswith(prefijos_ao)
                )
                if not coincide_codigo:
                    continue
                if validador_edad is not None and not validador_edad(it["edad_anios"]):
                    continue
                conteos_ao[it["mes"]][cod] += 1
                codigos_encontrados.add(cod)

            codigos_visibles = list(codigos_ao)
            for cod in sorted(codigos_encontrados):
                if cod not in codigos_ao_set:
                    codigos_visibles.append(cod)

            mensual_ao: Dict[str, Dict[str, Any]] = {}
            totales_cie: Dict[str, int] = {c: 0 for c in codigos_visibles}
            total_ao = 0

            for m in meses:
                conteos_mes = {c: conteos_ao[m].get(c, 0) for c in codigos_visibles}
                suma_mes = sum(conteos_mes.values())
                mensual_ao[m] = {
                    "total": suma_mes,
                    "conteos_cie": conteos_mes,
                }
                total_ao += suma_mes
                for c, val in conteos_mes.items():
                    totales_cie[c] += val

            actividades.append(
                {
                    "codigo": ao["codigo"],
                    "titulo": ao["titulo"],
                    "criterio_edad": ao.get("criterio_edad", "Todas las edades"),
                    "codigos_cie": codigos_visibles,
                    "total_acumulado": total_ao,
                    "conteos_cie_total": totales_cie,
                    "mensual": mensual_ao,
                }
            )

        return {
            "modulo": "Salud Mental",
            "ups": sorted(self.UPS_SALUD_MENTAL),
            "meses": meses,
            "meses_faltantes": meses_faltantes,
            "descripciones_cie": descripciones_cie,
            "actividades": actividades,
        }
