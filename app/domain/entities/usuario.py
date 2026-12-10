from dataclasses import dataclass
from enum import Enum
from typing import Dict, FrozenSet, Optional


class RolUsuario(str, Enum):
    ADMIN = "ADMIN"
    CONSULTA = "CONSULTA"


class PermisoCRUD(str, Enum):
    CREATE = "C"
    READ = "R"
    UPDATE = "U"
    DELETE = "D"


PERMISOS_POR_ROL: Dict[str, FrozenSet[str]] = {
    RolUsuario.ADMIN.value: frozenset({
        PermisoCRUD.CREATE.value,
        PermisoCRUD.READ.value,
        PermisoCRUD.UPDATE.value,
        PermisoCRUD.DELETE.value,
    }),
    RolUsuario.CONSULTA.value: frozenset({
        PermisoCRUD.READ.value,
    }),
}


@dataclass
class Usuario:
    """Entidad de dominio para usuarios y control de permisos CRUD."""
    id: Optional[int]
    username: str
    rol: str
    activo: bool = True
    nombre_completo: Optional[str] = None

    @property
    def permisos(self) -> FrozenSet[str]:
        return PERMISOS_POR_ROL.get(self.rol.upper(), frozenset())

    def tiene_permiso(self, permiso: str) -> bool:
        return self.activo and permiso.upper() in self.permisos
