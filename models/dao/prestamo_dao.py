from typing import Optional, Tuple, Dict, Any
from datetime import datetime, date, timedelta
import re
import pandas as pd
import pyodbc
from .base_dao import BaseDAO


class PrestamoDAO(BaseDAO):
    """Gestión de Préstamos, Devoluciones y vistas asociadas."""

    def get_prestamos_activos_df(self, search: Optional[str] = None) -> pd.DataFrame:
        """
        Consulta la vista VW_PrestamosActivos con búsqueda opcional.
        """
        sql = """
            SELECT 
                IdPrestamo,
                DNI,
                Cliente,
                Telefono,
                CodigoEjemplar,
                Titulo,
                Editorial,
                Idioma,
                FechaPrestamo,
                FechaDevolucionEsperada,
                EstadoPrestamo,
                Bibliotecario
            FROM dbo.VW_PrestamosActivos
            WHERE 1=1
        """
        params = []
        if search:
            like = f"%{search.strip()}%"
            sql += " AND (DNI LIKE ? OR Cliente LIKE ? OR CodigoEjemplar LIKE ? OR Titulo LIKE ?)"
            params.extend([like, like, like, like])

        sql += " ORDER BY FechaDevolucionEsperada ASC;"
        return self.query_df(sql, params if params else None)

    def registrar_prestamo(
        self,
        id_cliente: int,
        id_ejemplar: int,
        id_usuario_registro: int,
        fecha_devolucion_esperada: date,
        observaciones: Optional[str] = None,
    ) -> Tuple[bool, str]:
        """
        Inserta un préstamo en la tabla Prestamos.
        El Trigger TR_ValidarYPrestarEjemplar evalúa las 3 reglas de negocio críticas:
        1. Cliente suspendido.
        2. Ejemplar no disponible.
        3. Préstamo activo duplicado de la misma edición.
        Si alguna falla, se lanza RAISERROR y se captura aquí para informar al usuario.
        """
        sql = """
            INSERT INTO dbo.Prestamos (
                IdCliente,
                IdEjemplar,
                IdUsuarioRegistro,
                FechaPrestamo,
                FechaDevolucionEsperada,
                Observaciones
            )
            VALUES (?, ?, ?, GETDATE(), ?, ?);
        """
        try:
            with self.db.session() as cursor:
                cursor.execute(
                    sql,
                    (
                        id_cliente,
                        id_ejemplar,
                        id_usuario_registro,
                        fecha_devolucion_esperada,
                        observaciones.strip() if observaciones else None,
                    ),
                )
            return True, "Préstamo registrado exitosamente. Ejemplar físico marcado como PRESTADO."
        except pyodbc.Error as e:
            # Extraer mensaje amigable del RAISERROR
            raw_msg = str(e)
            match = re.search(r"\[SQL Server\](.*?)(\(\d+\)|$)", raw_msg)
            if match:
                clean_msg = match.group(1).strip()
            else:
                clean_msg = raw_msg
            return False, clean_msg
        except Exception as e:
            return False, f"Error inesperado al registrar préstamo: {e}"

    def devolver_prestamo(
        self,
        id_prestamo: int,
        observaciones_devolucion: Optional[str] = None,
    ) -> Tuple[bool, str]:
        """
        Registra la devolución de un préstamo.
        Al actualizar IdEstado a 'Devuelto', el trigger TR_DevolverEjemplar libera
        automáticamente el ejemplar físico cambiando su estado a 'Disponible'.
        """
        # Obtener IdEstado 'Devuelto'
        sql_estado = "SELECT IdEstado FROM dbo.Estados WHERE TablaRelacionada = 'Prestamos' AND NombreEstado = 'Devuelto';"
        row_estado = self.fetch_one(sql_estado)
        if not row_estado:
            return False, "Error de configuración: Estado 'Devuelto' no encontrado."
        id_estado_devuelto = row_estado[0]

        sql = """
            UPDATE dbo.Prestamos
            SET IdEstado = ?,
                FechaDevolucionReal = GETDATE(),
                Observaciones = CASE 
                    WHEN ? IS NOT NULL AND LTRIM(RTRIM(?)) <> '' 
                    THEN ISNULL(Observaciones + ' | Devolución: ', '') + ? 
                    ELSE Observaciones 
                END
            WHERE IdPrestamo = ?;
        """
        try:
            obs = observaciones_devolucion.strip() if observaciones_devolucion else ""
            rows = self.execute_non_query(
                sql, (id_estado_devuelto, obs, obs, obs, id_prestamo)
            )
            if rows > 0:
                return True, "Devolución registrada correctamente. Ejemplar físico liberado a DISPONIBLE."
            return False, "No se encontró el préstamo especificado."
        except pyodbc.Error as e:
            return False, f"Error en base de datos al devolver: {e}"
        except Exception as e:
            return False, f"Error inesperado al devolver: {e}"

    def get_historial_completo_df(self, search: Optional[str] = None) -> pd.DataFrame:
        sql = """
            SELECT 
                p.IdPrestamo,
                c.DNI,
                c.Nombres + ' ' + c.Apellidos AS Cliente,
                ej.CodigoEjemplar,
                l.Titulo,
                le.ISBN,
                p.FechaPrestamo,
                p.FechaDevolucionEsperada,
                p.FechaDevolucionReal,
                est.NombreEstado AS Estado,
                u.NombreUsuario AS RegistradoPor,
                p.Observaciones
            FROM dbo.Prestamos p
            JOIN dbo.Clientes c ON p.IdCliente = c.IdCliente
            JOIN dbo.Ejemplares ej ON p.IdEjemplar = ej.IdEjemplar
            JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Estados est ON p.IdEstado = est.IdEstado
            JOIN dbo.Usuarios u ON p.IdUsuarioRegistro = u.IdUsuario
            WHERE 1=1
        """
        params = []
        if search:
            like = f"%{search.strip()}%"
            sql += " AND (c.DNI LIKE ? OR c.Nombres LIKE ? OR c.Apellidos LIKE ? OR ej.CodigoEjemplar LIKE ? OR l.Titulo LIKE ?)"
            params.extend([like, like, like, like, like])

        sql += " ORDER BY p.FechaPrestamo DESC;"
        return self.query_df(sql, params if params else None)
