from typing import Optional, List, Dict, Any, Tuple
import pandas as pd
from models.dao.cliente_dao import ClienteDAO
from models.entities.cliente import Cliente
from models.entities.catalogo import Estado
from utils.validators import Validators


class ClienteController:
    """Controlador de lectores (Clientes)."""

    def __init__(self):
        self.cliente_dao = ClienteDAO()

    def get_clientes_df(self, search: Optional[str] = None) -> pd.DataFrame:
        return self.cliente_dao.list_df(search)

    def get_clientes_lookup(self) -> List[Dict[str, Any]]:
        return self.cliente_dao.get_clientes_lookup()

    def get_estados_clientes(self) -> List[Estado]:
        return self.cliente_dao.get_estados_clientes()

    def registrar_cliente(
        self,
        dni: str,
        nombres: str,
        apellidos: str,
        telefono: Optional[str] = None,
        correo: Optional[str] = None,
        id_estado: int = 10,
    ) -> Tuple[bool, str]:
        ok, msg = Validators.validate_dni(dni)
        if not ok:
            return False, msg

        ok, msg = Validators.validate_required(nombres, "Nombres")
        if not ok:
            return False, msg

        ok, msg = Validators.validate_required(apellidos, "Apellidos")
        if not ok:
            return False, msg

        ok, msg = Validators.validate_email(correo)
        if not ok:
            return False, msg

        # Verificar unicidad de DNI
        existente = self.cliente_dao.get_by_dni(dni)
        if existente:
            return False, f"Ya existe un lector registrado con el DNI {dni} ({existente.nombre_completo})."

        try:
            nuevo = Cliente(
                id_cliente=0,
                dni=dni.strip(),
                nombres=nombres.strip(),
                apellidos=apellidos.strip(),
                telefono=telefono.strip() if telefono else None,
                correo=correo.strip() if correo else None,
                id_estado=id_estado,
            )
            id_cli = self.cliente_dao.create(nuevo)
            return True, f"Lector registrado exitosamente con ID {id_cli}."
        except Exception as e:
            return False, f"Error al registrar lector: {e}"

    def actualizar_cliente(
        self,
        id_cliente: int,
        dni: str,
        nombres: str,
        apellidos: str,
        telefono: Optional[str],
        correo: Optional[str],
        id_estado: int,
    ) -> Tuple[bool, str]:
        ok, msg = Validators.validate_required(nombres, "Nombres")
        if not ok:
            return False, msg

        ok, msg = Validators.validate_required(apellidos, "Apellidos")
        if not ok:
            return False, msg

        ok, msg = Validators.validate_email(correo)
        if not ok:
            return False, msg

        try:
            actualizado = Cliente(
                id_cliente=id_cliente,
                dni=dni.strip(),
                nombres=nombres.strip(),
                apellidos=apellidos.strip(),
                telefono=telefono.strip() if telefono else None,
                correo=correo.strip() if correo else None,
                id_estado=id_estado,
            )
            rows = self.cliente_dao.update(actualizado)
            if rows > 0:
                return True, "Datos del lector actualizados correctamente."
            return False, "No se encontró el lector para actualizar."
        except Exception as e:
            return False, f"Error al actualizar lector: {e}"

    def cambiar_estado(self, id_cliente: int, id_estado: int) -> Tuple[bool, str]:
        try:
            rows = self.cliente_dao.set_estado(id_cliente, id_estado)
            if rows > 0:
                return True, "Estado del lector modificado con éxito."
            return False, "No se encontró el lector especificado."
        except Exception as e:
            return False, f"Error al modificar estado del lector: {e}"
