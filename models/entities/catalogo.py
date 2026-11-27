from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class Categoria:
    id_categoria: int
    nombre_categoria: str
    descripcion: Optional[str] = None


@dataclass
class Editorial:
    id_editorial: int
    nombre_editorial: str
    pais: Optional[str] = None


@dataclass
class Idioma:
    id_idioma: int
    nombre_idioma: str
    codigo_iso: Optional[str] = None


@dataclass
class Autor:
    id_autor: int
    nombres: str
    apellidos: str
    nacionalidad: Optional[str] = None

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}".strip()


@dataclass
class Estado:
    id_estado: int
    nombre_estado: str
    ambito: Optional[str] = None
    tabla_relacionada: Optional[str] = None
    descripcion: Optional[str] = None


@dataclass
class Libro:
    id_libro: int
    titulo: str
    id_categoria: int
    categoria_nombre: Optional[str] = None
    fecha_registro: Optional[datetime] = None


@dataclass
class LibroEdicion:
    id_edicion: int
    id_libro: int
    id_editorial: int
    id_idioma: int
    isbn: str
    numero_edicion: str
    anio_publicacion: int
    numero_paginas: Optional[int] = None
    resumen: Optional[str] = None
    resena_editorial: Optional[str] = None
    titulo_libro: Optional[str] = None
    editorial_nombre: Optional[str] = None
    idioma_nombre: Optional[str] = None
    autores: Optional[str] = None


@dataclass
class Ejemplar:
    id_ejemplar: int
    id_edicion: int
    codigo_ejemplar: str
    ubicacion_estante: str
    id_estado: int
    estado_nombre: Optional[str] = None
    observacion_fisica: Optional[str] = None
    fecha_ingreso: Optional[datetime] = None
    titulo_libro: Optional[str] = None
    isbn: Optional[str] = None
