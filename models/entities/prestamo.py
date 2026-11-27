from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional


@dataclass
class Prestamo:
    id_prestamo: int
    id_cliente: int
    id_ejemplar: int
    id_usuario_registro: int
    fecha_prestamo: datetime
    fecha_devolucion_esperada: date
    fecha_devolucion_real: Optional[datetime] = None
    id_estado: int = 7
    observaciones: Optional[str] = None
    # Atributos de vistas y joins
    cliente_dni: Optional[str] = None
    cliente_nombre: Optional[str] = None
    cliente_telefono: Optional[str] = None
    codigo_ejemplar: Optional[str] = None
    libro_titulo: Optional[str] = None
    editorial_nombre: Optional[str] = None
    idioma_nombre: Optional[str] = None
    bibliotecario: Optional[str] = None
    estado_nombre: Optional[str] = None

    @property
    def esta_activo(self) -> bool:
        return (self.estado_nombre or "").lower() == "activo"

    @property
    def esta_devuelto(self) -> bool:
        return (self.estado_nombre or "").lower() == "devuelto"
