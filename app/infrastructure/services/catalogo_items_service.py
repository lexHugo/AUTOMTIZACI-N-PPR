from typing import Any, Dict, List, Optional

from app.infrastructure.services.ppr1001_pediatria import PPR1001_Atenciones_Service


class CatalogoItemsService:
    """
    Servicio encargado de la lógica de mapeo y enriquecimiento de códigos
    CIE-10 asociados a las Actividades Operativas del PPR1001, leyendo
    directamente de la fuente única `PPR1001_Atenciones_Service.CIE_POR_AO`.
    """

    @staticmethod
    def normalizar_codigos_filtro(codigos: Optional[str]) -> Optional[List[str]]:
        """Convierte una cadena separada por comas en una lista normalizada de códigos."""
        if not codigos:
            return None
        lista = [c.strip().upper() for c in codigos.split(",") if c and c.strip()]
        return lista or None

    def obtener_codigos_ao(self, codigo_ao: str) -> List[Dict[str, str]]:
        """Retorna los códigos CIE-10 configurados para una AO desde la fuente única."""
        clave = (codigo_ao or "").strip()
        if clave == "nuemonia":
            clave = "neumonia"
        codigos = PPR1001_Atenciones_Service.CIE_POR_AO.get(clave, [])
        return [{"codigo": c} for c in codigos]

    def enriquecer_items_ao(
        self,
        codigo_ao: str,
        catalogo_rows: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Combina los códigos de la AO con las descripciones recuperadas de catalogo_items."""
        config_items = self.obtener_codigos_ao(codigo_ao)
        if not config_items:
            return []

        por_codigo = {
            (row.get("codigo_item") or "").strip().upper(): row
            for row in catalogo_rows
        }

        resultado: List[Dict[str, Any]] = []
        for cfg in config_items:
            cod = cfg["codigo"].strip().upper()
            cat = por_codigo.get(cod)
            tipo_fallback = "CPMS" if cod.replace(".", "").isdigit() else "CIE10"
            resultado.append(
                {
                    "codigo_item": cod,
                    "tipo_codigo": cat["tipo_codigo"] if cat else tipo_fallback,
                    "descripcion": (
                        cat["descripcion"]
                        if cat
                        else "Sin descripción registrada en catalogo_items"
                    ),
                    "encontrado_en_catalogo": cat is not None,
                }
            )
        return resultado
