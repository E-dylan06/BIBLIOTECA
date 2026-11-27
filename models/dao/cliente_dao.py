from typing import Optional, List, Dict, Any
import pandas as pd
from models.entities.cliente import Cliente
from models.entities.catalogo import Estado
from .base_dao import BaseDAO


class ClienteDAO(BaseDAO):
    """Acceso a datos para Clientes (Lectores)."""

    def list_all(self, search: Optional[str] = None) -> List[Cliente]:
        sql = """
            SELECT c.IdCliente, c.DNI, c.Nombres, c.Apellidos, c.Telefono, 
                   c.Correo, c.IdEstado, e.NombreEstado, c.FechaRegistro
            FROM dbo.Clientes c
            JOIN dbo.Estados e ON c.IdEstado = e.IdEstado
            WHERE 1=1
        """
        params = []
        if search:
            like = f"%{search.strip()}%"
            sql += " AND (c.DNI LIKE ? OR c.Nombres LIKE ? OR c.Apellidos LIKE ? OR c.Correo LIKE ?)"
            params.extend([like, like, like, like])

        sql += " ORDER BY c.Apellidos, c.Nombres;"
        rows = self.fetch_all(sql, tuple(params) if params else None)
        return [
            Cliente(
                id_cliente=r.IdCliente,
                dni=r.DNI,
                nombres=r.Nombres,
                apellidos=r.Apellidos,
                telefono=r.Telefono,
                correo=r.Correo,
                id_estado=r.IdEstado,
                estado_nombre=r.NombreEstado,
                fecha_registro=r.FechaRegistro,
            )
            for r in rows
        ]

    def list_df(self, search: Optional[str] = None) -> pd.DataFrame:
        sql = """
            SELECT 
                c.IdCliente,
                c.DNI,
                c.Nombres + ' ' + c.Apellidos AS NombreCompleto,
                c.Telefono,
                c.Correo,
                e.NombreEstado AS Estado,
                c.FechaRegistro
            FROM dbo.Clientes c
            JOIN dbo.Estados e ON c.IdEstado = e.IdEstado
            WHERE 1=1
        """
        params = []
        if search:
            like = f"%{search.strip()}%"
            sql += " AND (c.DNI LIKE ? OR c.Nombres LIKE ? OR c.Apellidos LIKE ? OR c.Correo LIKE ?)"
            params.extend([like, like, like, like])

        sql += " ORDER BY c.Apellidos, c.Nombres;"
        return self.query_df(sql, params if params else None)

    def get_by_dni(self, dni: str) -> Optional[Cliente]:
        sql = """
            SELECT c.IdCliente, c.DNI, c.Nombres, c.Apellidos, c.Telefono, 
                   c.Correo, c.IdEstado, e.NombreEstado, c.FechaRegistro
            FROM dbo.Clientes c
            JOIN dbo.Estados e ON c.IdEstado = e.IdEstado
            WHERE c.DNI = ?;
        """
        row = self.fetch_one(sql, (dni.strip(),))
        if not row:
            return None
        return Cliente(
            id_cliente=row.IdCliente,
            dni=row.DNI,
            nombres=row.Nombres,
            apellidos=row.Apellidos,
            telefono=row.Telefono,
            correo=row.Correo,
            id_estado=row.IdEstado,
            estado_nombre=row.NombreEstado,
            fecha_registro=row.FechaRegistro,
        )

    def get_by_id(self, id_cliente: int) -> Optional[Cliente]:
        sql = """
            SELECT c.IdCliente, c.DNI, c.Nombres, c.Apellidos, c.Telefono, 
                   c.Correo, c.IdEstado, e.NombreEstado, c.FechaRegistro
            FROM dbo.Clientes c
            JOIN dbo.Estados e ON c.IdEstado = e.IdEstado
            WHERE c.IdCliente = ?;
        """
        row = self.fetch_one(sql, (id_cliente,))
        if not row:
            return None
        return Cliente(
            id_cliente=row.IdCliente,
            dni=row.DNI,
            nombres=row.Nombres,
            apellidos=row.Apellidos,
            telefono=row.Telefono,
            correo=row.Correo,
            id_estado=row.IdEstado,
            estado_nombre=row.NombreEstado,
            fecha_registro=row.FechaRegistro,
        )

    def create(self, cliente: Cliente) -> int:
        sql = """
            INSERT INTO dbo.Clientes (DNI, Nombres, Apellidos, Telefono, Correo, IdEstado)
            VALUES (?, ?, ?, ?, ?, ?);
        """
        return self.execute_scalar_insert(
            sql,
            (
                cliente.dni.strip(),
                cliente.nombres.strip(),
                cliente.apellidos.strip(),
                cliente.telefono.strip() if cliente.telefono else None,
                cliente.correo.strip() if cliente.correo else None,
                cliente.id_estado,
            ),
        )

    def update(self, cliente: Cliente) -> int:
        sql = """
            UPDATE dbo.Clientes
            SET Nombres = ?,
                Apellidos = ?,
                Telefono = ?,
                Correo = ?,
                IdEstado = ?
            WHERE IdCliente = ?;
        """
        return self.execute_non_query(
            sql,
            (
                cliente.nombres.strip(),
                cliente.apellidos.strip(),
                cliente.telefono.strip() if cliente.telefono else None,
                cliente.correo.strip() if cliente.correo else None,
                cliente.id_estado,
                cliente.id_cliente,
            ),
        )

    def set_estado(self, id_cliente: int, id_estado: int) -> int:
        sql = "UPDATE dbo.Clientes SET IdEstado = ? WHERE IdCliente = ?;"
        return self.execute_non_query(sql, (id_estado, id_cliente))

    def get_estados_clientes(self) -> List[Estado]:
        sql = """
            SELECT IdEstado, NombreEstado, Ambito, TablaRelacionada, Descripcion
            FROM dbo.Estados
            WHERE TablaRelacionada = 'Clientes'
            ORDER BY IdEstado;
        """
        rows = self.fetch_all(sql)
        return [
            Estado(
                id_estado=r.IdEstado,
                nombre_estado=r.NombreEstado,
                ambito=r.Ambito,
                tabla_relacionada=r.TablaRelacionada,
                descripcion=r.Descripcion,
            )
            for r in rows
        ]

    def get_clientes_lookup(self) -> List[Dict[str, Any]]:
        sql = """
            SELECT c.IdCliente, c.DNI, c.Nombres + ' ' + c.Apellidos AS NombreCompleto, e.NombreEstado
            FROM dbo.Clientes c
            JOIN dbo.Estados e ON c.IdEstado = e.IdEstado
            ORDER BY c.Apellidos, c.Nombres;
        """
        rows = self.fetch_all(sql)
        return [
            {
                "id_cliente": r.IdCliente,
                "dni": r.DNI,
                "nombre": r.NombreCompleto,
                "estado": r.NombreEstado,
                "display": f"{r.DNI} - {r.NombreCompleto} ({r.NombreEstado})",
            }
            for r in rows
        ]
