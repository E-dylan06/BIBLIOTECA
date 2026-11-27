from typing import Dict, Any
import pandas as pd
from .base_dao import BaseDAO


class ReporteDAO(BaseDAO):
    """Extracción y agregación de DataFrames para analítica, KPIs y reportes Excel."""

    def get_dashboard_kpis(self) -> Dict[str, Any]:
        """Obtiene métricas clave para el Dashboard."""
        sql_ejemplares = """
            SELECT 
                COUNT(*) AS TotalEjemplares,
                SUM(CASE WHEN e.NombreEstado = 'Disponible' THEN 1 ELSE 0 END) AS Disponibles,
                SUM(CASE WHEN e.NombreEstado = 'Prestado' THEN 1 ELSE 0 END) AS Prestados,
                SUM(CASE WHEN e.NombreEstado IN ('Dañado', 'En Reposición', 'Mantenimiento', 'Baja') THEN 1 ELSE 0 END) AS NoOperativos
            FROM dbo.Ejemplares ej
            JOIN dbo.Estados e ON ej.IdEstado = e.IdEstado;
        """
        row_ej = self.fetch_one(sql_ejemplares)

        sql_prestamos = """
            SELECT 
                SUM(CASE WHEN e.NombreEstado = 'Activo' THEN 1 ELSE 0 END) AS Activos,
                SUM(CASE WHEN e.NombreEstado = 'Atrasado' OR (e.NombreEstado = 'Activo' AND CAST(p.FechaDevolucionEsperada AS DATE) < CAST(GETDATE() AS DATE)) THEN 1 ELSE 0 END) AS Atrasados,
                SUM(CASE WHEN e.NombreEstado = 'Devuelto' THEN 1 ELSE 0 END) AS Devueltos
            FROM dbo.Prestamos p
            JOIN dbo.Estados e ON p.IdEstado = e.IdEstado;
        """
        row_pr = self.fetch_one(sql_prestamos)

        sql_clientes = """
            SELECT 
                COUNT(*) AS TotalClientes,
                SUM(CASE WHEN e.NombreEstado = 'Habilitado' THEN 1 ELSE 0 END) AS Habilitados,
                SUM(CASE WHEN e.NombreEstado = 'Suspendido' THEN 1 ELSE 0 END) AS Suspendidos
            FROM dbo.Clientes c
            JOIN dbo.Estados e ON c.IdEstado = e.IdEstado;
        """
        row_cl = self.fetch_one(sql_clientes)

        sql_obras = "SELECT COUNT(*) FROM dbo.Libros;"
        row_ob = self.fetch_one(sql_obras)

        return {
            "total_obras": row_ob[0] if row_ob else 0,
            "total_ejemplares": row_ej.TotalEjemplares if row_ej and row_ej.TotalEjemplares else 0,
            "disponibles": row_ej.Disponibles if row_ej and row_ej.Disponibles else 0,
            "prestados": row_ej.Prestados if row_ej and row_ej.Prestados else 0,
            "no_operativos": row_ej.NoOperativos if row_ej and row_ej.NoOperativos else 0,
            "prestamos_activos": row_pr.Activos if row_pr and row_pr.Activos else 0,
            "prestamos_atrasados": row_pr.Atrasados if row_pr and row_pr.Atrasados else 0,
            "prestamos_devueltos": row_pr.Devueltos if row_pr and row_pr.Devueltos else 0,
            "total_clientes": row_cl.TotalClientes if row_cl and row_cl.TotalClientes else 0,
            "clientes_habilitados": row_cl.Habilitados if row_cl and row_cl.Habilitados else 0,
            "clientes_suspendidos": row_cl.Suspendidos if row_cl and row_cl.Suspendidos else 0,
        }

    def get_reporte_catalogo_stock(self) -> pd.DataFrame:
        """Reporte de catálogo general consolidado con conteo de stock."""
        sql = """
            SELECT 
                Titulo AS [Título de Obra],
                Categoria AS [Categoría],
                Editorial AS [Editorial],
                Idioma AS [Idioma],
                NumeroEdicion AS [Edición],
                ISBN AS [ISBN],
                Autores AS [Autores],
                TotalEjemplaresFisicos AS [Total Copias],
                Disponibles AS [Disponibles],
                Prestados AS [Prestados],
                NoOperativos AS [No Operativos],
                EstadoDisponibilidad AS [Disponibilidad]
            FROM dbo.VW_CatalogoEdicionesStock
            ORDER BY Titulo, NumeroEdicion;
        """
        return self.query_df(sql)

    def get_reporte_prestamos_activos(self) -> pd.DataFrame:
        """Reporte de préstamos actualmente vigentes o en curso."""
        sql = """
            SELECT 
                p.IdPrestamo AS [ID Préstamo],
                c.DNI AS [DNI Lector],
                c.Nombres + ' ' + c.Apellidos AS [Nombre Lector],
                c.Telefono AS [Teléfono],
                c.Correo AS [Correo],
                ej.CodigoEjemplar AS [Código Ejemplar],
                l.Titulo AS [Libro],
                le.ISBN AS [ISBN],
                CONVERT(VARCHAR(10), p.FechaPrestamo, 120) AS [Fecha Préstamo],
                CONVERT(VARCHAR(10), p.FechaDevolucionEsperada, 120) AS [Fecha Límite],
                CASE 
                    WHEN CAST(p.FechaDevolucionEsperada AS DATE) < CAST(GETDATE() AS DATE) 
                    THEN 'VENCIDO (' + CAST(DATEDIFF(day, p.FechaDevolucionEsperada, GETDATE()) AS VARCHAR) + ' días)'
                    ELSE 'A TIEMPO'
                END AS [Situación],
                u.NombreUsuario AS [Bibliotecario]
            FROM dbo.Prestamos p
            JOIN dbo.Clientes c ON p.IdCliente = c.IdCliente
            JOIN dbo.Ejemplares ej ON p.IdEjemplar = ej.IdEjemplar
            JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Estados est ON p.IdEstado = est.IdEstado
            JOIN dbo.Usuarios u ON p.IdUsuarioRegistro = u.IdUsuario
            WHERE est.NombreEstado IN ('Activo', 'Atrasado')
            ORDER BY p.FechaDevolucionEsperada ASC;
        """
        return self.query_df(sql)

    def get_reporte_morosidad(self) -> pd.DataFrame:
        """Reporte detallado de préstamos vencidos y lectores con retraso."""
        sql = """
            SELECT 
                p.IdPrestamo AS [ID Préstamo],
                c.DNI AS [DNI],
                c.Nombres + ' ' + c.Apellidos AS [Lector Moroso],
                c.Telefono AS [Teléfono],
                c.Correo AS [Correo],
                ej.CodigoEjemplar AS [Ejemplar],
                l.Titulo AS [Libro],
                CONVERT(VARCHAR(10), p.FechaPrestamo, 120) AS [Fecha Salida],
                CONVERT(VARCHAR(10), p.FechaDevolucionEsperada, 120) AS [Fecha Vencimiento],
                DATEDIFF(day, p.FechaDevolucionEsperada, GETDATE()) AS [Días de Atraso],
                p.Observaciones AS [Observaciones]
            FROM dbo.Prestamos p
            JOIN dbo.Clientes c ON p.IdCliente = c.IdCliente
            JOIN dbo.Ejemplares ej ON p.IdEjemplar = ej.IdEjemplar
            JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Estados est ON p.IdEstado = est.IdEstado
            WHERE est.NombreEstado IN ('Activo', 'Atrasado')
              AND CAST(p.FechaDevolucionEsperada AS DATE) < CAST(GETDATE() AS DATE)
            ORDER BY [Días de Atraso] DESC;
        """
        return self.query_df(sql)

    def get_reporte_inventario_fisico(self) -> pd.DataFrame:
        """Reporte de estado de todo el inventario físico de ejemplares."""
        sql = """
            SELECT 
                ej.CodigoEjemplar AS [Código],
                l.Titulo AS [Libro],
                le.NumeroEdicion AS [Edición],
                le.ISBN AS [ISBN],
                ed.NombreEditorial AS [Editorial],
                ej.UbicacionEstante AS [Ubicación],
                est.NombreEstado AS [Estado Físico],
                ej.ObservacionFisica AS [Observación de Deterioro/Detalle],
                CONVERT(VARCHAR(10), ej.FechaIngreso, 120) AS [Fecha Ingreso]
            FROM dbo.Ejemplares ej
            JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Editoriales ed ON le.IdEditorial = ed.IdEditorial
            JOIN dbo.Estados est ON ej.IdEstado = est.IdEstado
            ORDER BY ej.CodigoEjemplar;
        """
        return self.query_df(sql)
