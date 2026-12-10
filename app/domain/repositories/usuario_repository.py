from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.usuario import Usuario


class UsuarioRepositoryInterface(ABC):
    """Puerto de persistencia para gestión de usuarios y autenticación."""

    @abstractmethod
    def obtener_por_username(self, username: str) -> Optional[dict]:
        """Retorna el diccionario con datos y password_hash del usuario, o None."""
        raise NotImplementedError

    @abstractmethod
    def crear_usuario(
        self,
        username: str,
        password_hash: str,
        rol: str,
        nombre_completo: Optional[str] = None,
        activo: bool = True,
    ) -> Usuario:
        """Crea un nuevo usuario en la base de datos."""
        raise NotImplementedError

    @abstractmethod
    def contar_usuarios(self) -> int:
        """Retorna la cantidad total de usuarios registrados."""
        raise NotImplementedError
