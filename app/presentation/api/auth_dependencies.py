from typing import Callable, Optional
from fastapi import Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.application.use_cases.autenticar_usuario_use_case import AutenticarUsuarioUseCase
from app.domain.entities.usuario import Usuario
from app.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlite_usuario_repository import SqliteUsuarioRepository
from app.infrastructure.services.auth_service import AuthService

COOKIE_NAME = "access_token"


def get_usuario_repository(db: Session = Depends(get_db)) -> UsuarioRepositoryInterface:
    return SqliteUsuarioRepository(db)


def get_auth_service() -> AuthService:
    return AuthService()


def get_autenticar_usuario_use_case(
    usuario_repo: UsuarioRepositoryInterface = Depends(get_usuario_repository),
    auth_service: AuthService = Depends(get_auth_service),
) -> AutenticarUsuarioUseCase:
    return AutenticarUsuarioUseCase(
        usuario_repo=usuario_repo,
        auth_service=auth_service,
    )


def extraer_token(request: Request) -> Optional[str]:
    cookie_token = request.cookies.get(COOKIE_NAME)
    if cookie_token:
        return cookie_token
    auth_header = request.headers.get("Authorization", "")
    if auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip()
    return None


def get_current_user(
    request: Request,
    use_case: AutenticarUsuarioUseCase = Depends(get_autenticar_usuario_use_case),
) -> Usuario:
    token = extraer_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado. Inicia sesión para acceder a este recurso.",
        )
    usuario = use_case.obtener_usuario_desde_token(token)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión inválida o expirada. Vuelve a iniciar sesión.",
        )
    return usuario


def require_permiso(permiso: str) -> Callable[..., Usuario]:
    """Valida identidad JWT y permiso CRUD ('C', 'R', 'U', 'D') para endpoints API."""
    def _checker(usuario: Usuario = Depends(get_current_user)) -> Usuario:
        if not usuario.tiene_permiso(permiso):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Acceso denegado. El rol '{usuario.rol}' no tiene permiso "
                    f"'{permiso.upper()}' para este recurso."
                ),
            )
        return usuario

    return _checker


def require_html_permiso(permiso: str):
    """
    Valida acceso a páginas HTML:
    - Sin sesión válida -> redirige a /login (302).
    - Sin permiso CRUD requerido -> responde 403 Forbidden.
    """
    def _checker(
        request: Request,
        use_case: AutenticarUsuarioUseCase = Depends(get_autenticar_usuario_use_case),
    ) -> Optional[HTMLResponse]:
        token = extraer_token(request)
        usuario = use_case.obtener_usuario_desde_token(token) if token else None
        if not usuario:
            return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
        if not usuario.tiene_permiso(permiso):
            return HTMLResponse(
                content=(
                    "<div style='font-family:sans-serif;max-width:480px;margin:80px auto;text-align:center'>"
                    "<h2>403 - Acceso Denegado</h2>"
                    f"<p>Tu rol (<strong>{usuario.rol}</strong>) solo tiene permiso de lectura y no puede acceder a este recurso.</p>"
                    "<a href='/'>Volver al inicio</a>"
                    "</div>"
                ),
                status_code=status.HTTP_403_FORBIDDEN,
            )
        return None

    return _checker
