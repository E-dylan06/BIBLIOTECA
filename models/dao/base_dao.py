import warnings
from typing import Any, List, Optional
import pandas as pd
import pyodbc
from config.database import db


class BaseDAO:
    """Clase base con métodos utilitarios de acceso a datos y soporte para pandas."""

    def __init__(self):
        self.db = db

    def query_df(self, sql: str, params: Optional[List[Any]] = None) -> pd.DataFrame:
        """
        Ejecuta una consulta SQL y retorna los datos en un DataFrame de pandas.
        """
        conn = self.db.create_connection()
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=UserWarning)
                return pd.read_sql(sql, conn, params=params)
        finally:
            conn.close()

    def fetch_all(self, sql: str, params: Optional[tuple] = None) -> list[pyodbc.Row]:
        """Ejecuta una consulta SELECT y retorna todas las filas."""
        with self.db.session() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchall()

    def fetch_one(self, sql: str, params: Optional[tuple] = None) -> Optional[pyodbc.Row]:
        """Ejecuta una consulta SELECT y retorna una única fila o None."""
        with self.db.session() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchone()

    def execute_non_query(self, sql: str, params: Optional[tuple] = None) -> int:
        """Ejecuta INSERT, UPDATE o DELETE y retorna las filas afectadas."""
        with self.db.session() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.rowcount

    def execute_scalar_insert(self, sql: str, params: Optional[tuple] = None) -> int:
        """Ejecuta un INSERT con SCOPE_IDENTITY() y retorna el ID autogenerado."""
        cleaned_sql = sql.strip().rstrip(";")
        full_sql = f"SET NOCOUNT ON; {cleaned_sql}; SELECT SCOPE_IDENTITY();"
        with self.db.session() as cursor:
            if params:
                cursor.execute(full_sql, params)
            else:
                cursor.execute(full_sql)
            
            # Asegurar posicionamiento sobre el conjunto de resultados
            while cursor.description is None:
                if not cursor.nextset():
                    break
            row = cursor.fetchone() if cursor.description is not None else None
            return int(row[0]) if row and row[0] is not None else 0
