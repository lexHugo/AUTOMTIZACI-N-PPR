from collections import defaultdict
from typing import Dict, List, Optional, Set, Union
from app.domain.entities.variables_ppr import VariablesPPR
from app.application.dtos.indicadores_dto import IndicadorVacunasDTO, IndicadorDTO
from app.application.ports.ppr_calculator_port import PPRCalculatorPort


class PPR1001Service(PPRCalculatorPort):
    """
    Servicio de cálculo de las 9 Actividades Operativas del PPR1001
    según las especificaciones técnicas oficiales de HIS MINSA.
    """

    # Códigos CPT / CIE-10 utilizados por las 9 Actividades Operativas de Inmunizaciones
    CODIGOS_RELEVANTES: Set[str] = {
        "90722", "90707", "90701", "90585", "90744",
        "90657", "90658", "90670", "T881", "Z001",
    }

    @staticmethod
    def _agrupar_por_cita(variables: List[VariablesPPR]) -> Dict[str, List[VariablesPPR]]:
        """Agrupa los registros del HIS por Id_cita."""
        citas = defaultdict(list)
        for v in variables:
            citas[v.Id_cita].append(v)
        return citas

    def _obtener_citas(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> Dict[str, List[VariablesPPR]]:
        """
        Retorna el diccionario de citas de forma eficiente:
        - Si ya viene agrupado (dict), lo usa directamente en O(1) tiempo sin re-agrupar.
        - Si viene como lista plana (list), lo agrupa una sola vez.
        """
        if isinstance(datos, dict):
            return datos
        return self._agrupar_por_cita(datos)

    @staticmethod
    def _norm(val: Optional[str]) -> str:
        """Normaliza cadenas a mayúsculas sin espacios extremos."""
        return val.strip().upper() if val else ""

    # =========================================================================
    # AO: 3325401 - VACUNACION NINO < 1 ANO (PENTAVALENTE 3)
    # =========================================================================
    def calcular_3325401(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        cpt_validos: Set[str] = {"90722"}
        labs_validos: Set[str] = {"3"}
        cumplen = 0

        for items in citas.values():
            if any(
                item.edad_en_meses() < 12
                and self._norm(item.Codigo_Item) in cpt_validos
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            ):
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325402 - VACUNACION NINO = 1 ANO (SPR 1)
    # =========================================================================
    def calcular_3325402(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        labs_validos: Set[str] = {"1"}
        cumplen = 0

        for items in citas.values():
            if any(
                (item.edad_en_anios() == 1 or 12 <= item.edad_en_meses() <= 23)
                and self._norm(item.Codigo_Item) == "90707"
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            ):
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325403 - VACUNACION NINO = 4 ANOS (2º REFUERZO DPT)
    # =========================================================================
    def calcular_3325403(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        labs_validos: Set[str] = {"DA"}
        cumplen = 0

        for items in citas.values():
            if any(
                (item.edad_en_anios() == 4 or 48 <= item.edad_en_meses() <= 59)
                and self._norm(item.Codigo_Item) == "90701"
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            ):
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325404 - VACUNACION NINO RECIEN NACIDO (BCG + HvB)
    # =========================================================================
    def calcular_3325404(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        labs_validos: Set[str] = {"", "1"}
        cumplen = 0

        for items in citas.values():
            tiene_bcg = any(
                item.edad_en_dias() <= 28
                and self._norm(item.Codigo_Item) == "90585"
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            )
            tiene_hvb = any(
                item.edad_en_dias() <= 28
                and self._norm(item.Codigo_Item) == "90744"
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            )
            if tiene_bcg and tiene_hvb:
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325405 - VACUNACION NINO = 2 ANOS (INFLUENZA PEDIATRICA)
    # =========================================================================
    def calcular_3325405(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        labs_validos: Set[str] = {"DU"}
        cumplen = 0

        for items in citas.values():
            if any(
                (item.edad_en_anios() == 2)
                and self._norm(item.Codigo_Item) == "90657"
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            ):
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325406 - VACUNACION NINO = 3 ANOS (INFLUENZA)
    # =========================================================================
    def calcular_3325406(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        cpt_validos: Set[str] = {"90658"}
        labs_validos: Set[str] = {"DU"}
        cumplen = 0

        for items in citas.values():
            if any(
                (item.edad_en_anios() == 3 or 36 <= item.edad_en_meses() <= 47)
                and self._norm(item.Codigo_Item) in cpt_validos
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            ):
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325407 - VACUNACION NINO DE MADRE CON VIH (NEUMOCOCO 3)
    # =========================================================================
    def calcular_3325407(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        labs_validos: Set[str] = {"3"}
        cumplen = 0

        for items in citas.values():
            tiene_neumococo = any(
                (item.edad_en_anios() < 1)
                and self._norm(item.Codigo_Item) == "90670"
                and self._norm(item.Tipo_Diagnostico) == "D"
                and self._norm(item.Valor_Lab) in labs_validos
                for item in items
            )

            if tiene_neumococo:
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325408 - ATENCION DE EVENTOS ADVERSOS A VACUNAS (ESAVI)
    # =========================================================================
    def calcular_3325408(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        cie_esavi: Set[str] = {"T881"}
        cumplen = 0

        for items in citas.values():
            es_esavi = any(
                (self._norm(item.Codigo_Item) in cie_esavi and self._norm(item.Tipo_Diagnostico) in {"P", "D", "R"})
                for item in items
            )
            if es_esavi:
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # AO: 3325508 - SEGUIMIENTO DEL NINO Y NINA DE ALTO RIESGO
    # =========================================================================
    def calcular_3325508(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> str:
        citas = self._obtener_citas(datos)
        cumplen = 0

        for items in citas.values():
            es_alto_riesgo = any(
                (
                    self._norm(item.Id_ups) in {"301202", "303712"}
                    and self._norm(item.Codigo_Item) == "Z001"
                    and self._norm(item.Tipo_Diagnostico) in {"D", "R"}
                )
                for item in items
            )
            if es_alto_riesgo:
                cumplen += 1

        return str(cumplen)

    # =========================================================================
    # CONSOLIDADOR GENERAL (AGRUPA EXACTAMENTE 1 VEZ EN MEMORIA)
    # =========================================================================
    def calcular_todos(
        self, datos: Union[Dict[str, List[VariablesPPR]], List[VariablesPPR]]
    ) -> IndicadorVacunasDTO:
        """
        Agrupa los datos UNA SOLA VEZ (o reutiliza el dict si ya viene agrupado)
        y ejecuta todas las fórmulas en O(1) para máxima velocidad y seguridad.
        """
        citas = self._obtener_citas(datos)

        return IndicadorVacunasDTO(
            act_operativa_3325401=self.calcular_3325401(citas),
            act_operativa_3325402=self.calcular_3325402(citas),
            act_operativa_3325403=self.calcular_3325403(citas),
            act_operativa_3325404=self.calcular_3325404(citas),
            act_operativa_3325405=self.calcular_3325405(citas),
            act_operativa_3325406=self.calcular_3325406(citas),
            act_operativa_3325407=self.calcular_3325407(citas),
            act_operativa_3325408=self.calcular_3325408(citas),
            act_operativa_3325508=self.calcular_3325508(citas),
        )
