from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String

from app.infrastructure.database.session import Base


class UsuarioModel(Base):
    """
    Tabla de Usuarios para autenticación JWT y control de acceso por roles (RBAC).
    """
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    rol = Column(String(50), index=True, nullable=False)  # "ADMIN" o "CONSULTA"
    nombre_completo = Column(String(200), nullable=True)
    activo = Column(Boolean, default=True, nullable=False)
    fecha_creacion = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Usuario(username='{self.username}', rol='{self.rol}', activo={self.activo})>"
