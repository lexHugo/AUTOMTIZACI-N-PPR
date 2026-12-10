from typing import Optional
from sqlalchemy.orm import Session

from app.domain.entities.usuario import Usuario
from app.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from app.infrastructure.models.usuario_model import UsuarioModel


class SqliteUsuarioRepository(UsuarioRepositoryInterface):
    """Implementación SQLite/SQLAlchemy para el repositorio de usuarios."""

    def __init__(self, db_session: Session):
        self.db = db_session

    def obtener_por_username(self, username: str) -> Optional[dict]:
        user_norm = (username or "").strip().lower()
        row = (
            self.db.query(UsuarioModel)
            .filter(UsuarioModel.username == user_norm)
            .first()
        )
        if not row:
            return None
        return {
            "id": row.id,
            "username": row.username,
            "password_hash": row.password_hash,
            "rol": row.rol,
            "nombre_completo": row.nombre_completo,
            "activo": row.activo,
        }

    def crear_usuario(
        self,
        username: str,
        password_hash: str,
        rol: str,
        nombre_completo: Optional[str] = None,
        activo: bool = True,
    ) -> Usuario:
        model = UsuarioModel(
            username=username.strip().lower(),
            password_hash=password_hash,
            rol=rol.strip().upper(),
            nombre_completo=nombre_completo,
            activo=activo,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return Usuario(
            id=model.id,
            username=model.username,
            rol=model.rol,
            activo=model.activo,
            nombre_completo=model.nombre_completo,
        )

    def contar_usuarios(self) -> int:
        return self.db.query(UsuarioModel).count()
