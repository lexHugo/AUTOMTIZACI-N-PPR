from typing import Any, Dict, Optional

from app.domain.repositories.salud_mental_repository import SaludMentalRepositoryInterface
from app.infrastructure.services.salud_mental_service import SaludMentalService


class ConsultarSaludMentalUseCase:
    """
    Caso de uso para consultar el cuadro mensual de Salud Mental
    orquestando el repositorio y el servicio de negocio.
    """

    def __init__(
        self,
        salud_mental_repo: SaludMentalRepositoryInterface,
        salud_mental_service: SaludMentalService,
    ):
        self.salud_mental_repo = salud_mental_repo
        self.salud_mental_service = salud_mental_service

    def ejecutar(self, anio: Optional[int] = None) -> Dict[str, Any]:
        """Obtiene los ítems filtrados y descripciones desde el repositorio y aplica reglas por AO."""
        meses_con_datos = self.salud_mental_repo.obtener_meses_disponibles(anio=anio)
        todos_codigos = self.salud_mental_service.obtener_todos_codigos_cie()
        todos_prefijos = self.salud_mental_service.obtener_todos_prefijos_cie()

        items_salud_mental = (
            self.salud_mental_repo.obtener_items_salud_mental(
                ups_validas=self.salud_mental_service.obtener_todas_ups(),
                codigos_cie=todos_codigos,
                prefijos_cie=todos_prefijos,
                anio=anio,
            )
            if meses_con_datos and (todos_codigos or todos_prefijos)
            else []
        )
        descripciones_cie = self.salud_mental_repo.obtener_descripciones_cie(
            codigos_cie=todos_codigos,
            prefijos_cie=todos_prefijos,
        )

        return self.salud_mental_service.construir_cuadro_salud_mental(
            meses_con_datos=meses_con_datos,
            items_salud_mental=items_salud_mental,
            descripciones_cie=descripciones_cie,
        )
