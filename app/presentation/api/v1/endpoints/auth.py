from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel

from app.application.use_cases.autenticar_usuario_use_case import AutenticarUsuarioUseCase
from app.domain.entities.usuario import Usuario
from app.domain.exceptions.domain_exceptions import DomainException
from app.infrastructure.config.settings import settings
from app.presentation.api.auth_dependencies import (
    COOKIE_NAME,
    get_autenticar_usuario_use_case,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["Autenticación & Roles"])


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    summary="Iniciar sesión y emitir JWT en cookie HttpOnly",
)
def login(
    payload: LoginRequest,
    response: Response,
    use_case: AutenticarUsuarioUseCase = Depends(get_autenticar_usuario_use_case),
) -> Dict[str, Any]:
    try:
        resultado = use_case.login(username=payload.username, password=payload.password)
    except DomainException as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        )

    response.set_cookie(
        key=COOKIE_NAME,
        value=resultado["access_token"],
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
        path="/",
    )
    return resultado


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Cerrar sesión y limpiar cookie JWT",
)
def logout(response: Response) -> Dict[str, str]:
    response.delete_cookie(key=COOKIE_NAME, path="/")
    return {"mensaje": "Sesión cerrada correctamente."}


@router.get(
    "/me",
    status_code=status.HTTP_200_OK,
    summary="Obtener identidad, rol y permisos CRUD del usuario autenticado",
)
def me(usuario: Usuario = Depends(get_current_user)) -> Dict[str, Any]:
    return {
        "username": usuario.username,
        "rol": usuario.rol,
        "nombre_completo": usuario.nombre_completo,
        "permisos": sorted(usuario.permisos),
    }
