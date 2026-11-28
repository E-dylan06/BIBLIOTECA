from typing import Optional, List, Dict, Any, Tuple
import pandas as pd
from models.dao.catalogo_dao import CatalogoDAO
from models.entities.catalogo import Categoria, Editorial, Idioma, Autor, Estado, Libro, LibroEdicion
from utils.validators import Validators


class CatalogoController:
    """Controlador de gestión del catálogo de libros, ediciones y ejemplares físicos."""

    def __init__(self):
        self.catalogo_dao = CatalogoDAO()

    def get_catalogo_stock(
        self, search: Optional[str] = None, id_categoria: Optional[int] = None
    ) -> pd.DataFrame:
        return self.catalogo_dao.get_catalogo_stock_df(search, id_categoria)

    def get_catalogo_df(
        self, search: Optional[str] = None, id_categoria: Optional[int] = None
    ) -> pd.DataFrame:
        return self.get_catalogo_stock(search, id_categoria)

    def get_ejemplares_df(
        self, id_edicion: Optional[int] = None, search: Optional[str] = None
    ) -> pd.DataFrame:
        return self.catalogo_dao.get_ejemplares_df(id_edicion, search)

    def get_ejemplares_disponibles(self) -> List[Dict[str, Any]]:
        return self.catalogo_dao.get_ejemplares_disponibles()

    def get_ediciones_lookup(self) -> List[Dict[str, Any]]:
        return self.catalogo_dao.get_all_ediciones_lookup()

    def get_categorias(self) -> List[Categoria]:
        return self.catalogo_dao.get_categorias()

    def get_editoriales(self) -> List[Editorial]:
        return self.catalogo_dao.get_editoriales()

    def get_idiomas(self) -> List[Idioma]:
        return self.catalogo_dao.get_idiomas()

    def get_autores(self) -> List[Autor]:
        return self.catalogo_dao.get_autores()

    def get_estados_ejemplares(self) -> List[Estado]:
        return self.catalogo_dao.get_estados_ejemplares()

    def registrar_libro_con_edicion(
        self,
        titulo: str,
        id_categoria: int,
        id_editorial: int,
        id_idioma: int,
        isbn: str,
        numero_edicion: str = "1ra Edición",
        anio_publicacion_str: str = "2024",
        numero_paginas_str: Optional[str] = None,
        resumen: Optional[str] = None,
        resena: Optional[str] = None,
        id_autores: Optional[List[int]] = None,
    ) -> Tuple[bool, str]:
        # Validaciones de entrada
        ok, msg = Validators.validate_required(titulo, "Título")
        if not ok:
            return False, msg

        ok, msg = Validators.validate_isbn(isbn)
        if not ok:
            return False, msg

        if self.catalogo_dao.existe_isbn(isbn):
            return False, f"El ISBN '{isbn}' ya se encuentra registrado en el sistema para otra edición."

        ok, msg = Validators.validate_positive_int(anio_publicacion_str, "Año de Publicación")
        if not ok:
            return False, msg
        anio = int(anio_publicacion_str)

        paginas = None
        if numero_paginas_str and numero_paginas_str.strip():
            ok, msg = Validators.validate_positive_int(numero_paginas_str, "Número de Páginas")
            if not ok:
                return False, msg
            paginas = int(numero_paginas_str)

        if not id_autores:
            return False, "Debe seleccionar al menos un autor para la edición."

        try:
            # 1. Crear Obra conceptual
            id_libro = self.catalogo_dao.create_libro(titulo, id_categoria)
            if not id_libro:
                return False, "No se pudo registrar la obra conceptual en la base de datos."

            # 2. Crear Edición y asignar autores
            id_edicion = self.catalogo_dao.create_edicion(
                id_libro=id_libro,
                id_editorial=id_editorial,
                id_idioma=id_idioma,
                isbn=isbn,
                numero_edicion=numero_edicion or "1ra Edición",
                anio_publicacion=anio,
                numero_paginas=paginas,
                resumen=resumen,
                resena_editorial=resena,
                id_autores=id_autores,
            )
            return True, f"Libro y Edición creados exitosamente (ID Edición: {id_edicion})."
        except Exception as e:
            return False, f"Error al registrar en catálogo: {e}"

    def registrar_ejemplar(
        self,
        id_edicion: int,
        codigo_ejemplar: str,
        ubicacion_estante: str,
        id_estado: int,
        observacion: Optional[str] = None,
    ) -> Tuple[bool, str]:
        ok, msg = Validators.validate_required(codigo_ejemplar, "Código de Ejemplar")
        if not ok:
            return False, msg

        ok, msg = Validators.validate_required(ubicacion_estante, "Ubicación en Estante")
        if not ok:
            return False, msg

        try:
            id_ej = self.catalogo_dao.create_ejemplar(
                id_edicion=id_edicion,
                codigo_ejemplar=codigo_ejemplar,
                ubicacion_estante=ubicacion_estante,
                id_estado=id_estado,
                observacion=observacion,
            )
            return True, f"Ejemplar {codigo_ejemplar.upper()} registrado exitosamente (ID: {id_ej})."
        except Exception as e:
            return False, f"Error al registrar ejemplar: {e}"

    def actualizar_estado_ejemplar(
        self, id_ejemplar: int, id_estado: int, observacion: Optional[str] = None
    ) -> Tuple[bool, str]:
        try:
            rows = self.catalogo_dao.update_estado_ejemplar(id_ejemplar, id_estado, observacion)
            if rows > 0:
                return True, "Estado físico del ejemplar actualizado correctamente."
            return False, "No se encontró el ejemplar especificado."
        except Exception as e:
            return False, f"Error al actualizar estado: {e}"

    def existe_isbn(self, isbn: str) -> bool:
        """Verifica si ya existe una edición registrada con dicho ISBN."""
        return self.catalogo_dao.existe_isbn(isbn)

    def cambiar_estado_ejemplar(
        self,
        id_ejemplar: int,
        id_estado: Optional[int] = None,
        id_nuevo_estado: Optional[int] = None,
        observacion: Optional[str] = None,
    ) -> Tuple[bool, str]:
        """Actualiza el estado físico de un ejemplar."""
        target_id = id_estado if id_estado is not None else id_nuevo_estado
        if target_id is None:
            return False, "Debe especificar el nuevo estado del ejemplar."
        return self.actualizar_estado_ejemplar(id_ejemplar, target_id, observacion)
