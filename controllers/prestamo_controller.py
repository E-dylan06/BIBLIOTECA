from typing import Optional, Tuple
from datetime import date, timedelta
import pandas as pd
from models.dao.prestamo_dao import PrestamoDAO
from controllers.auth_controller import AuthController


class PrestamoController:
    """Controlador para el registro de préstamos y devoluciones físicas."""

    def __init__(self):
        self.prestamo_dao = PrestamoDAO()

    def get_prestamos_activos_df(self, search: Optional[str] = None) -> pd.DataFrame:
        return self.prestamo_dao.get_prestamos_activos_df(search)

    def get_historial_df(self, search: Optional[str] = None) -> pd.DataFrame:
        return self.prestamo_dao.get_historial_completo_df(search)

    def registrar_prestamo(
        self,
        id_cliente: int,
        id_ejemplar: int,
        dias_prestamo: int,
        observaciones: Optional[str] = None,
    ) -> Tuple[bool, str]:
        # Validar usuario autenticado
        user = AuthController.get_current_user()
        if not user:
            return False, "Error de sesión: No hay un usuario autenticado para registrar la operación."

        if not id_cliente or id_cliente <= 0:
            return False, "Debe seleccionar un lector para el préstamo."

        if not id_ejemplar or id_ejemplar <= 0:
            return False, "Debe seleccionar un ejemplar físico disponible."

        if dias_prestamo <= 0:
            return False, "El plazo del préstamo debe ser de al menos 1 día."

        fecha_esperada = date.today() + timedelta(days=dias_prestamo)

        # Delegar al DAO (el trigger en SQL Server validará y disparará RAISERROR si corresponde)
        return self.prestamo_dao.registrar_prestamo(
            id_cliente=id_cliente,
            id_ejemplar=id_ejemplar,
            id_usuario_registro=user.id_usuario,
            fecha_devolucion_esperada=fecha_esperada,
            observaciones=observaciones,
        )

    def devolver_prestamo(
        self,
        id_prestamo: int,
        observaciones_devolucion: Optional[str] = None,
        observaciones: Optional[str] = None,
    ) -> Tuple[bool, str]:
        if not id_prestamo or id_prestamo <= 0:
            return False, "Identificador de préstamo no válido."

        obs = observaciones_devolucion if observaciones_devolucion is not None else observaciones

        # El trigger TR_DevolverEjemplar liberará el ejemplar físico en SQL Server automáticamente
        return self.prestamo_dao.devolver_prestamo(id_prestamo, obs)
