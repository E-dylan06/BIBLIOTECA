from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Rol:
    id_rol: int
    nombre_rol: str
    descripcion: Optional[str] = None


@dataclass
class Usuario:
    id_usuario: int
    id_rol: int
    nombre_completo: str
    nombre_usuario: str
    contrasena_hash: str
    activo: bool
    nombre_rol: Optional[str] = None
    fecha_creacion: Optional[datetime] = None

    @property
    def username(self) -> str:
        return self.nombre_usuario

    @property
    def es_admin(self) -> bool:
        return (self.nombre_rol or "").lower() == "administrador"

    @property
    def es_bibliotecario(self) -> bool:
        return (self.nombre_rol or "").lower() == "bibliotecario"
