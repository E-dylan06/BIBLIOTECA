import os
from contextlib import contextmanager
from typing import Generator
import pyodbc
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv(override=True)


class DatabaseConnection:
    """
    Gestor de conexión a SQL Server bajo el patrón Singleton y Context Manager.
    Soporta autenticación de Windows (Trusted_Connection) y SQL Server Authentication.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._init_config()
        return cls._instance

    def _init_config(self):
        self.server = os.getenv("DB_SERVER", r".\SQLEXPRESS")
        self.database = os.getenv("DB_NAME", "BibliotecaNormalizada")
        self.user = os.getenv("DB_USER", "")
        self.password = os.getenv("DB_PASS", "")
        self.driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
        self.trusted_conn = os.getenv("DB_TRUSTED_CONNECTION", "yes").lower() in ("yes", "true", "1")
        self.trust_cert = os.getenv("DB_TRUST_SERVER_CERTIFICATE", "yes").lower() in ("yes", "true", "1")

    def get_connection_string(self) -> str:
        parts = [
            f"DRIVER={{{self.driver}}}",
            f"SERVER={self.server}",
            f"DATABASE={self.database}",
        ]
        if self.trusted_conn or not self.user:
            parts.append("Trusted_Connection=yes")
        else:
            parts.append(f"UID={self.user}")
            parts.append(f"PWD={self.password}")

        if self.trust_cert:
            parts.append("TrustServerCertificate=yes")

        return ";".join(parts) + ";"

    def create_connection(self) -> pyodbc.Connection:
        """Crea y retorna una nueva conexión pyodbc."""
        conn_str = self.get_connection_string()
        return pyodbc.connect(conn_str, autocommit=False)

    @contextmanager
    def session(self) -> Generator[pyodbc.Cursor, None, None]:
        """
        Context manager que gestiona automáticamente commits y rollbacks.
        Uso:
            with DatabaseConnection().session() as cursor:
                cursor.execute(...)
        """
        conn = self.create_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def test_connection(self) -> tuple[bool, str]:
        """Verifica la conectividad con la base de datos."""
        try:
            with self.session() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return True, "Conexión a SQL Server exitosa."
        except Exception as e:
            return False, f"Error al conectar con SQL Server: {e}"


# Instancia singleton accesible globalmente
db = DatabaseConnection()
