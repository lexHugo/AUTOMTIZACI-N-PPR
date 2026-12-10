from typing import Any, Dict, Optional

from app.domain.entities.usuario import Usuario
from app.domain.exceptions.domain_exceptions import DomainException
from app.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from app.infrastructure.services.auth_service import AuthService


class AutenticarUsuarioUseCase:
    """
    Caso de uso para autenticar usuarios, emitir JWT y validar permisos CRUD por recurso.
    """

    def __init__(
        self,
        usuario_repo: UsuarioRepositoryInterface,
        auth_service: AuthService,
    ):
        self.usuario_repo = usuario_repo
        self.auth_service = auth_service

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """Valida credenciales y genera el JWT con identidad y rol."""
        record = self.usuario_repo.obtener_por_username(username)
        if not record or not self.auth_service.verify_password(password, record["password_hash"]):
            raise DomainException("Usuario o contraseña incorrectos.")
        if not record.get("activo", False):
            raise DomainException("El usuario se encuentra desactivado.")

        usuario = Usuario(
            id=record["id"],
            username=record["username"],
            rol=record["rol"],
            activo=record["activo"],
            nombre_completo=record.get("nombre_completo"),
        )
        token = self.auth_service.create_access_token(
            subject=usuario.username,
            rol=usuario.rol,
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "username": usuario.username,
                "rol": usuario.rol,
                "nombre_completo": usuario.nombre_completo,
                "permisos": sorted(usuario.permisos),
            },
        }

    def obtener_usuario_desde_token(self, token: str) -> Optional[Usuario]:
        """Decodifica el JWT y verifica en BD que el usuario siga activo."""
        payload = self.auth_service.decode_access_token(token)
        if not payload:
            return None
        username = payload.get("sub")
        if not username:
            return None

        record = self.usuario_repo.obtener_por_username(username)
        if not record or not record.get("activo", False):
            return None

        return Usuario(
            id=record["id"],
            username=record["username"],
            rol=record["rol"],
            activo=record["activo"],
            nombre_completo=record.get("nombre_completo"),
        )
