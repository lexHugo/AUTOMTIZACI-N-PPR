from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Request, status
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
from app.presentation.api.auth_dependencies import require_html_permiso


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ciclo de vida de la aplicación. Inicializa el Data Mart en SQLite y usuarios iniciales."""
    try:
        from app.infrastructure.database.session import SessionLocal, init_db
        from app.infrastructure.repositories.sqlite_usuario_repository import SqliteUsuarioRepository
        from app.infrastructure.services.auth_service import AuthService

        init_db()
        db = SessionLocal()
        try:
            AuthService.asegurar_usuarios_iniciales(SqliteUsuarioRepository(db))
        finally:
            db.close()
        print(">> [App] Data Mart SQLite PPR1001 y usuarios iniciales listos.")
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
PEDIATRIA_FILE_PATH = WEB_DIR / "pediatria.html"
SALUD_MENTAL_FILE_PATH = WEB_DIR / "salud_mental.html"
SALUD_MENTAL_DETALLE_FILE_PATH = WEB_DIR / "salud_mental_detalle.html"
INDICADORES_FILE_PATH = WEB_DIR / "indicadores.html"
AO_DETALLE_FILE_PATH = WEB_DIR / "ao_detalle.html"
CALCULOS_FILE_PATH = WEB_DIR / "calculos.html"
CARGAS_FILE_PATH = WEB_DIR / "cargas.html"
LOGIN_FILE_PATH = WEB_DIR / "login.html"

# Montar directorio estático para servir css/ y js/
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/login", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_login():
    """Sirve la pantalla de inicio de sesión."""
    if LOGIN_FILE_PATH.exists():
        return HTMLResponse(content=LOGIN_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Login en construcción</h1>")


@app.get("/", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_ui(acceso=Depends(require_html_permiso("R"))):
    """Sirve el portal principal de programas (Pediatría, Salud Mental, Cargas)."""
    if acceso is not None:
        return acceso
    if UI_FILE_PATH.exists():
        return HTMLResponse(content=UI_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>UI en construcción</h1>")


@app.get("/pediatria", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_pediatria(acceso=Depends(require_html_permiso("R"))):
    """Sirve el panel del módulo de Pediatría PPR 1001."""
    if acceso is not None:
        return acceso
    if PEDIATRIA_FILE_PATH.exists():
        return HTMLResponse(content=PEDIATRIA_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Pediatría en construcción</h1>")


@app.get("/salud-mental", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_salud_mental(acceso=Depends(require_html_permiso("R"))):
    """Sirve el módulo de Salud Mental."""
    if acceso is not None:
        return acceso
    if SALUD_MENTAL_FILE_PATH.exists():
        return HTMLResponse(content=SALUD_MENTAL_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Salud Mental en construcción</h1>")


@app.get("/salud-mental/actividad/{codigo}", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_salud_mental_detalle(codigo: str, acceso=Depends(require_html_permiso("R"))):
    """Sirve la vista dedicada de una AO de Salud Mental con sus CIE-10 y meses navegables."""
    if acceso is not None:
        return acceso
    if SALUD_MENTAL_DETALLE_FILE_PATH.exists():
        return HTMLResponse(content=SALUD_MENTAL_DETALLE_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Detalle de Salud Mental en construcción</h1>")


@app.get("/inmunizaciones", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_inmunizaciones(acceso=Depends(require_html_permiso("R"))):
    """Sirve la matriz mensual dedicada de Inmunizaciones & Vacunas (9 AOs)."""
    if acceso is not None:
        return acceso
    if INDICADORES_FILE_PATH.exists():
        return HTMLResponse(content=INDICADORES_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Inmunizaciones en construcción</h1>")


@app.get("/morbilidad", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_morbilidad(acceso=Depends(require_html_permiso("R"))):
    """Sirve la matriz mensual dedicada de Morbilidad Infantil & Pediatría (16 AOs)."""
    if acceso is not None:
        return acceso
    if INDICADORES_FILE_PATH.exists():
        return HTMLResponse(content=INDICADORES_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Morbilidad en construcción</h1>")


@app.get("/actividad/{codigo}", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_actividad_detalle(codigo: str, acceso=Depends(require_html_permiso("R"))):
    """Sirve la vista dedicada de una Actividad Operativa con sus datos mensuales y descripciones CIE-10."""
    if acceso is not None:
        return acceso
    if AO_DETALLE_FILE_PATH.exists():
        return HTMLResponse(content=AO_DETALLE_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Detalle de Actividad en construcción</h1>")


@app.get("/calculos", response_class=HTMLResponse, tags=["Frontend UI"])
@app.get("/calcular-pp", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_calculos(acceso=Depends(require_html_permiso("R"))):
    """Sirve la nueva interfaz consolidada de Atenciones y Egresos Hospitalarios."""
    if acceso is not None:
        return acceso
    if CALCULOS_FILE_PATH.exists():
        return HTMLResponse(content=CALCULOS_FILE_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Módulo de Cálculos en construcción</h1>")


@app.get("/cargas", response_class=HTMLResponse, tags=["Frontend UI"])
def serve_cargas(acceso=Depends(require_html_permiso("C"))):
    """Sirve la pestaña centralizada para carga de archivos Excel/CSV (solo rol con permiso C)."""
    if acceso is not None:
        return acceso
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
