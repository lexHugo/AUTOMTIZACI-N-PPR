from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.infrastructure.models.datamart_models import ServicioHospitalarioModel
from app.infrastructure.services.ppr1001_egresos import PPR1001EgresosService
from app.presentation.api.auth_dependencies import require_permiso

router = APIRouter(prefix="/egresos", tags=["Egresos Hospitalarios"])


@router.post(
    "/cargar",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permiso("C"))],
    summary="Cargar archivo Excel o CSV de Egresos Hospitalarios",
    description=(
        "Recibe el archivo Excel (.xlsx, .xls) o CSV de egresos hospitalarios, desduplica "
        "por cuenta de atención y puebla las tablas `servicios_hospitalarios` y `egresos_hospitalarios`."
    ),
)
async def cargar_egresos_hospitalarios(
    file: UploadFile = File(..., description="Archivo Excel (.xlsx, .xls) o CSV de egresos hospitalarios"),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith((".xlsx", ".xls", ".csv")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de archivo inválido. Por favor sube un archivo con extensión .xlsx, .xls o .csv",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo proporcionado está vacío.",
        )

    service = PPR1001EgresosService()
    return service.procesar_y_guardar_archivo(
        db=db,
        file_content=file_bytes,
        nombre_archivo=file.filename,
    )


@router.get(
    "/cuadro",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permiso("R"))],
    summary="Consultar cuadro consolidado de egresos hospitalarios por servicio y mes",
    description=(
        "Retorna el conteo de egresos hospitalarios agrupado por servicio y mes, "
        "con filtros opcionales por año, condición de alta y departamento."
    ),
)
def obtener_cuadro_egresos(
    anio: Optional[int] = None,
    condicion_alta: Optional[str] = None,
    departamento: Optional[str] = None,
    db: Session = Depends(get_db),
):
    service = PPR1001EgresosService()
    return service.obtener_cuadro_egresos(
        db=db,
        anio=anio,
        condicion_alta=condicion_alta,
        departamento=departamento,
    )


@router.get(
    "/servicios",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permiso("R"))],
    summary="Listar servicios hospitalarios registrados",
)
def listar_servicios_hospitalarios(
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ServicioHospitalarioModel)
        .order_by(ServicioHospitalarioModel.nombre_servicio.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "codigo_servicio": r.codigo_servicio,
            "codigo_ups": r.codigo_ups,
            "nombre_servicio": r.nombre_servicio,
            "nombre_especialidad": r.nombre_especialidad,
            "nombre_departamento": r.nombre_departamento,
        }
        for r in rows
    ]
