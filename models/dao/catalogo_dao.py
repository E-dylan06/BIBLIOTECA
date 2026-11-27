from typing import Optional, List, Dict, Any
import pandas as pd
from models.entities.catalogo import (
    Categoria,
    Editorial,
    Idioma,
    Autor,
    Estado,
    Libro,
    LibroEdicion,
    Ejemplar,
)
from .base_dao import BaseDAO


class CatalogoDAO(BaseDAO):
    """Acceso a datos para Libros, Ediciones, Ejemplares y vistas de stock."""

    def get_catalogo_stock_df(
        self, search_text: Optional[str] = None, id_categoria: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Consulta la vista VW_CatalogoEdicionesStock con filtros opcionales de búsqueda y categoría.
        """
        sql = """
            SELECT 
                IdEdicion,
                Titulo,
                Categoria,
                Editorial,
                Idioma,
                NumeroEdicion,
                ISBN,
                Autores,
                TotalEjemplaresFisicos,
                Disponibles,
                Prestados,
                NoOperativos,
                EstadoDisponibilidad
            FROM dbo.VW_CatalogoEdicionesStock
            WHERE 1=1
        """
        params = []
        if search_text:
            like_val = f"%{search_text.strip()}%"
            sql += " AND (Titulo LIKE ? OR ISBN LIKE ? OR Autores LIKE ? OR Editorial LIKE ?)"
            params.extend([like_val, like_val, like_val, like_val])

        if id_categoria and id_categoria > 0:
            sql += " AND Categoria = (SELECT NombreCategoria FROM dbo.Categorias WHERE IdCategoria = ?)"
            params.append(id_categoria)

        sql += " ORDER BY Titulo, NumeroEdicion;"
        return self.query_df(sql, params if params else None)

    def existe_isbn(self, isbn: str) -> bool:
        """Verifica si un ISBN ya está registrado en la base de datos."""
        clean = isbn.replace("-", "").replace(" ", "").strip()
        sql = "SELECT 1 FROM dbo.LibroEdiciones WHERE REPLACE(REPLACE(ISBN, '-', ''), ' ', '') = ?;"
        row = self.fetch_one(sql, (clean,))
        return row is not None

    def get_libros(self) -> List[Libro]:
        sql = """
            SELECT l.IdLibro, l.Titulo, l.IdCategoria, c.NombreCategoria, l.FechaRegistro
            FROM dbo.Libros l
            JOIN dbo.Categorias c ON l.IdCategoria = c.IdCategoria
            ORDER BY l.Titulo;
        """
        rows = self.fetch_all(sql)
        return [
            Libro(
                id_libro=r.IdLibro,
                titulo=r.Titulo,
                id_categoria=r.IdCategoria,
                categoria_nombre=r.NombreCategoria,
                fecha_registro=r.FechaRegistro,
            )
            for r in rows
        ]

    def get_ediciones_by_libro(self, id_libro: int) -> List[LibroEdicion]:
        sql = """
            SELECT le.IdEdicion, le.IdLibro, le.IdEditorial, le.IdIdioma, le.ISBN, 
                   le.NumeroEdicion, le.AnioPublicacion, le.NumeroPaginas, le.Resumen, 
                   le.ResenaEditorial, ed.NombreEditorial, i.NombreIdioma,
                   (SELECT STRING_AGG(a.Nombres + ' ' + a.Apellidos, ', ') 
                    FROM dbo.EdicionAutores ea 
                    JOIN dbo.Autores a ON ea.IdAutor = a.IdAutor 
                    WHERE ea.IdEdicion = le.IdEdicion) AS Autores
            FROM dbo.LibroEdiciones le
            JOIN dbo.Editoriales ed ON le.IdEditorial = ed.IdEditorial
            JOIN dbo.Idiomas i ON le.IdIdioma = i.IdIdioma
            WHERE le.IdLibro = ?
            ORDER BY le.AnioPublicacion DESC;
        """
        rows = self.fetch_all(sql, (id_libro,))
        return [
            LibroEdicion(
                id_edicion=r.IdEdicion,
                id_libro=r.IdLibro,
                id_editorial=r.IdEditorial,
                id_idioma=r.IdIdioma,
                isbn=r.ISBN,
                numero_edicion=r.NumeroEdicion,
                anio_publicacion=r.AnioPublicacion,
                numero_paginas=r.NumeroPaginas,
                resumen=r.Resumen,
                resena_editorial=r.ResenaEditorial,
                editorial_nombre=r.NombreEditorial,
                idioma_nombre=r.NombreIdioma,
                autores=r.Autores,
            )
            for r in rows
        ]

    def get_all_ediciones_lookup(self) -> List[Dict[str, Any]]:
        sql = """
            SELECT le.IdEdicion, l.Titulo, le.ISBN, le.NumeroEdicion, ed.NombreEditorial
            FROM dbo.LibroEdiciones le
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Editoriales ed ON le.IdEditorial = ed.IdEditorial
            ORDER BY l.Titulo, le.NumeroEdicion;
        """
        rows = self.fetch_all(sql)
        return [
            {
                "id_edicion": r.IdEdicion,
                "display": f"{r.Titulo} (ISBN: {r.ISBN} | {r.NumeroEdicion} | {r.NombreEditorial})",
                "titulo": r.Titulo,
            }
            for r in rows
        ]

    def get_ejemplares_df(self, id_edicion: Optional[int] = None, search: Optional[str] = None) -> pd.DataFrame:
        sql = """
            SELECT 
                ej.IdEjemplar,
                ej.CodigoEjemplar,
                l.Titulo AS Libro,
                le.ISBN,
                le.NumeroEdicion AS Edicion,
                ej.UbicacionEstante AS Ubicacion,
                est.NombreEstado AS EstadoFisico,
                ej.ObservacionFisica AS Observaciones,
                ej.FechaIngreso
            FROM dbo.Ejemplares ej
            JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Estados est ON ej.IdEstado = est.IdEstado
            WHERE 1=1
        """
        params = []
        if id_edicion:
            sql += " AND ej.IdEdicion = ?"
            params.append(id_edicion)
        if search:
            like = f"%{search.strip()}%"
            sql += " AND (ej.CodigoEjemplar LIKE ? OR l.Titulo LIKE ? OR ej.UbicacionEstante LIKE ?)"
            params.extend([like, like, like])

        sql += " ORDER BY ej.CodigoEjemplar;"
        return self.query_df(sql, params if params else None)

    def get_ejemplares_disponibles(self) -> List[Dict[str, Any]]:
        """Retorna ejemplares físicos que están actualmente en estado 'Disponible' para prestar."""
        sql = """
            SELECT 
                ej.IdEjemplar,
                ej.CodigoEjemplar,
                ej.UbicacionEstante,
                l.Titulo,
                le.ISBN,
                le.NumeroEdicion,
                le.IdEdicion
            FROM dbo.Ejemplares ej
            JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
            JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
            JOIN dbo.Estados est ON ej.IdEstado = est.IdEstado
            WHERE est.TablaRelacionada = 'Ejemplares' AND est.NombreEstado = 'Disponible'
            ORDER BY l.Titulo, ej.CodigoEjemplar;
        """
        rows = self.fetch_all(sql)
        return [
            {
                "id_ejemplar": r.IdEjemplar,
                "codigo_ejemplar": r.CodigoEjemplar,
                "ubicacion": r.UbicacionEstante,
                "titulo": r.Titulo,
                "isbn": r.ISBN,
                "edicion": r.NumeroEdicion,
                "id_edicion": r.IdEdicion,
                "display": f"{r.CodigoEjemplar} - {r.Titulo} (Estante: {r.UbicacionEstante} | {r.ISBN})",
            }
            for r in rows
        ]

    def create_libro(self, titulo: str, id_categoria: int) -> int:
        sql = "INSERT INTO dbo.Libros (Titulo, IdCategoria) VALUES (?, ?)"
        return self.execute_scalar_insert(sql, (titulo.strip(), id_categoria))

    def create_edicion(
        self,
        id_libro: int,
        id_editorial: int,
        id_idioma: int,
        isbn: str,
        numero_edicion: str,
        anio_publicacion: int,
        numero_paginas: Optional[int],
        resumen: Optional[str],
        resena_editorial: Optional[str],
        id_autores: List[int],
    ) -> int:
        sql_ed = """
            INSERT INTO dbo.LibroEdiciones 
            (IdLibro, IdEditorial, IdIdioma, ISBN, NumeroEdicion, AnioPublicacion, NumeroPaginas, Resumen, ResenaEditorial)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        id_edicion = self.execute_scalar_insert(
            sql_ed,
            (
                id_libro,
                id_editorial,
                id_idioma,
                isbn.strip(),
                numero_edicion.strip(),
                anio_publicacion,
                numero_paginas,
                resumen.strip() if resumen else None,
                resena_editorial.strip() if resena_editorial else None,
            ),
        )
        if id_edicion and id_autores:
            with self.db.session() as cursor:
                for idx, id_aut in enumerate(id_autores):
                    rol = "Autor Principal" if idx == 0 else "Coautor"
                    cursor.execute(
                        "INSERT INTO dbo.EdicionAutores (IdEdicion, IdAutor, RolAutor) VALUES (?, ?, ?)",
                        (id_edicion, id_aut, rol),
                    )
        return id_edicion

    def create_ejemplar(
        self,
        id_edicion: int,
        codigo_ejemplar: str,
        ubicacion_estante: str,
        id_estado: int,
        observacion: Optional[str] = None,
    ) -> int:
        sql = """
            INSERT INTO dbo.Ejemplares (IdEdicion, CodigoEjemplar, UbicacionEstante, IdEstado, ObservacionFisica)
            VALUES (?, ?, ?, ?, ?)
        """
        return self.execute_scalar_insert(
            sql,
            (
                id_edicion,
                codigo_ejemplar.strip().upper(),
                ubicacion_estante.strip(),
                id_estado,
                observacion.strip() if observacion else None,
            ),
        )

    def update_estado_ejemplar(
        self, id_ejemplar: int, id_estado: int, observacion: Optional[str] = None
    ) -> int:
        sql = """
            UPDATE dbo.Ejemplares
            SET IdEstado = ?,
                ObservacionFisica = ISNULL(?, ObservacionFisica)
            WHERE IdEjemplar = ?;
        """
        return self.execute_non_query(sql, (id_estado, observacion, id_ejemplar))

    # Catálogos auxiliares (lookups)
    def get_categorias(self) -> List[Categoria]:
        sql = "SELECT IdCategoria, NombreCategoria FROM dbo.Categorias ORDER BY NombreCategoria;"
        rows = self.fetch_all(sql)
        return [Categoria(id_categoria=r.IdCategoria, nombre_categoria=r.NombreCategoria) for r in rows]

    def get_editoriales(self) -> List[Editorial]:
        sql = "SELECT IdEditorial, NombreEditorial, Pais FROM dbo.Editoriales ORDER BY NombreEditorial;"
        rows = self.fetch_all(sql)
        return [
            Editorial(id_editorial=r.IdEditorial, nombre_editorial=r.NombreEditorial, pais=r.Pais)
            for r in rows
        ]

    def get_idiomas(self) -> List[Idioma]:
        sql = "SELECT IdIdioma, NombreIdioma, CodigoISO FROM dbo.Idiomas ORDER BY NombreIdioma;"
        rows = self.fetch_all(sql)
        return [
            Idioma(id_idioma=r.IdIdioma, nombre_idioma=r.NombreIdioma, codigo_iso=r.CodigoISO)
            for r in rows
        ]

    def get_autores(self) -> List[Autor]:
        sql = "SELECT IdAutor, Nombres, Apellidos, Nacionalidad FROM dbo.Autores ORDER BY Apellidos, Nombres;"
        rows = self.fetch_all(sql)
        return [
            Autor(id_autor=r.IdAutor, nombres=r.Nombres, apellidos=r.Apellidos, nacionalidad=r.Nacionalidad)
            for r in rows
        ]

    def get_estados_ejemplares(self) -> List[Estado]:
        sql = """
            SELECT IdEstado, NombreEstado, Ambito, TablaRelacionada, Descripcion 
            FROM dbo.Estados 
            WHERE TablaRelacionada = 'Ejemplares' 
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
