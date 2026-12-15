from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, status

from app.application.use_cases.consultar_salud_mental_use_case import ConsultarSaludMentalUseCase
from app.presentation.api.auth_dependencies import require_permiso
from app.presentation.api.dependencies import get_consultar_salud_mental_use_case

router = APIRouter(prefix="/salud-mental", tags=["Salud Mental"])


@router.get(
    "/cuadro",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permiso("R"))],
    summary="Consultar matriz mensual de Salud Mental (AO 60613 y códigos CIE-10)",
)
def obtener_cuadro_salud_mental(
    anio: Optional[int] = None,
    use_case: ConsultarSaludMentalUseCase = Depends(get_consultar_salud_mental_use_case),
) -> Dict[str, Any]:
    return use_case.ejecutar(anio=anio)
