from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uvicorn

from app.domain.exceptions.domain_exceptions import (
    DomainException,
    InvalidPPRException,
)
from app.infrastructure.config.settings import settings
from app.presentation.api.v1.router import api_v1_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ciclo de vida de la aplicación. Inicializa el Data Mart en SQLite."""
    try:
        from app.infrastructure.database.session import init_db
        init_db()
        print(">> [App] Data Mart SQLite PPR1001 inicializado correctamente.")
    except Exception as exc:
        print(f">> [App - Advertencia] No se pudo inicializar la base de datos: {exc}")
    yield


app = FastAPI(
    title="Pediatría PPR1001 - Monitor de Actividades Operativas",
    description="Panel interactivo y API para cálculo de indicadores del programa presupuestal PPR1001 con tramas HIS MINSA.",
    version="1.0.0",
    lifespan=lifespan,
)

# -------------------------------------------------------------
# Manejadores de Excepciones de Dominio (Mapeo a HTTP Status)
# -------------------------------------------------------------
@app.exception_handler(InvalidPPRException)
async def invalid_ppr_handler(request: Request, exc: InvalidPPRException):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": str(exc), "error_type": "InvalidPPRData"},
    )


@app.exception_handler(DomainException)
async def domain_exception_handler(request: Request, exc: DomainException):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "error_type": "DomainRuleViolation"},
    )


# -------------------------------------------------------------
# Registro de Routers API
# -------------------------------------------------------------
app.include_router(api_v1_router, prefix="/api/v1")


# -------------------------------------------------------------
# Frontend UI y Archivos Estáticos (CSS, JS)
# -------------------------------------------------------------
WEB_DIR = Path(__file__).parent / "app" / "presentation" / "web"
UI_FILE_PATH = WEB_DIR / "index.html"
INDICADORES_FILE_PATH = WEB_DIR / "indicadores.html"
AO_DETALLE_FILE_PATH = WEB_DIR / "ao_detalle.html"
CALCULOS_FILE_PATH = WEB_DIR / "calculos.html"
CARGAS_FILE_PATH = WEB_DIR / "cargas.html"

# Montar directorio estático para servir css/ y js/
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_ui():
    """Sirve el portal principal con tarjetas de acceso a cada módulo."""
    if UI_FILE_PATH.exists():
        return HTMLResponse(content=UI_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>UI en construcción</h1>")


@app.get("/inmunizaciones", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_inmunizaciones():
    """Sirve la matriz mensual dedicada de Inmunizaciones & Vacunas (9 AOs)."""
    if INDICADORES_FILE_PATH.exists():
        return HTMLResponse(content=INDICADORES_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Inmunizaciones en construcción</h1>")


@app.get("/morbilidad", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_morbilidad():
    """Sirve la matriz mensual dedicada de Morbilidad Infantil & Pediatría (16 AOs)."""
    if INDICADORES_FILE_PATH.exists():
        return HTMLResponse(content=INDICADORES_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Morbilidad en construcción</h1>")


@app.get("/actividad/{codigo}", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_actividad_detalle(codigo: str):
    """Sirve la vista dedicada de una Actividad Operativa con sus datos mensuales y descripciones CPMS/CIE-10."""
    if AO_DETALLE_FILE_PATH.exists():
        return HTMLResponse(content=AO_DETALLE_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Detalle de Actividad en construcción</h1>")


@app.get("/calculos", response_class=HTMLResponse, tags=["Frontend UI"])
@app.get("/calcular-pp", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_calculos():
    """Sirve la nueva interfaz consolidada de Atenciones y Egresos Hospitalarios."""
    if CALCULOS_FILE_PATH.exists():
        return HTMLResponse(content=CALCULOS_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Cálculos en construcción</h1>")


@app.get("/cargas", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_cargas():
    """Sirve la pestaña centralizada para carga de archivos Excel/CSV (Readers)."""
    if CARGAS_FILE_PATH.exists():
        return HTMLResponse(content=CARGAS_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Cargas en construcción</h1>")


@app.get("/desglose-cie10", include_in_schema=False)
@app.get("/cie10", include_in_schema=False)
def redirect_cie10():
    """Redirige al panel unificado principal (indicadores y CIE-10 consolidados)."""
    return RedirectResponse(url="/", status_code=status.HTTP_308_PERMANENT_REDIRECT)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_DEBUG,
    )
