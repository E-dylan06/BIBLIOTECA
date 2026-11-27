from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Cliente:
    id_cliente: int
    dni: str
    nombres: str
    apellidos: str
    telefono: Optional[str] = None
    correo: Optional[str] = None
    id_estado: int = 10
    estado_nombre: Optional[str] = "Habilitado"
    fecha_registro: Optional[datetime] = None

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}".strip()

    @property
    def esta_habilitado(self) -> bool:
        return (self.estado_nombre or "").lower() == "habilitado"
