from typing import Any, Dict, List, Optional

from app.domain.repositories.datamart_repository import DataMartRepositoryInterface
from app.infrastructure.services.catalogo_items_service import CatalogoItemsService


class ConsultarCatalogoAOUseCase:
    """
    Caso de uso para consultar el catálogo CPMS/CIE-10 y el detalle
    de códigos asociados a una Actividad Operativa específica.
    """

    def __init__(
        self,
        datamart_repo: DataMartRepositoryInterface,
        catalogo_service: CatalogoItemsService,
    ):
        self.datamart_repo = datamart_repo
        self.catalogo_service = catalogo_service

    def guardar_catalogo(self, items_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Inserta o actualiza códigos del catálogo maestro CIE-10 y CPMS."""
        return self.datamart_repo.guardar_catalogo_items(items_list)

    def listar_catalogo(
        self,
        tipo_codigo: Optional[str] = None,
        buscar: Optional[str] = None,
        codigos: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Lista códigos del catálogo maestro con filtros opcionales."""
        lista_codigos = self.catalogo_service.normalizar_codigos_filtro(codigos)
        return self.datamart_repo.listar_catalogo_items(
            tipo_codigo=tipo_codigo,
            buscar=buscar,
            codigos=lista_codigos,
            limit=limit,
        )

    def obtener_detalle_cpms_ao(self, codigo_ao: str) -> Dict[str, Any]:
        """Obtiene los códigos CPMS/CIE-10 de una AO enriquecidos con su descripción."""
        config_items = self.catalogo_service.obtener_codigos_ao(codigo_ao)
        if not config_items:
            return {"codigo_ao": codigo_ao, "items": []}

        codigos = [item["codigo"] for item in config_items]
        catalogo_rows = self.datamart_repo.listar_catalogo_items(
            codigos=codigos,
            limit=len(codigos) + 10,
        )
        items_enriquecidos = self.catalogo_service.enriquecer_items_ao(
            codigo_ao=codigo_ao,
            catalogo_rows=catalogo_rows,
        )
        return {
            "codigo_ao": codigo_ao,
            "items": items_enriquecidos,
        }
