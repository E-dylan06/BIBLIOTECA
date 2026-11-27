from typing import Optional, List
import bcrypt
from models.entities.usuario import Usuario, Rol
from .base_dao import BaseDAO


class UsuarioDAO(BaseDAO):
    """Acceso a datos para Usuarios y Roles."""

    def get_by_username(self, username: str) -> Optional[Usuario]:
        sql = """
            SELECT u.IdUsuario, u.IdRol, u.NombreCompleto, u.NombreUsuario, 
                   u.ContrasenaHash, u.Activo, r.NombreRol, u.FechaCreacion
            FROM dbo.Usuarios u
            JOIN dbo.Roles r ON u.IdRol = r.IdRol
            WHERE u.NombreUsuario = ?;
        """
        row = self.fetch_one(sql, (username,))
        if not row:
            return None
        return Usuario(
            id_usuario=row.IdUsuario,
            id_rol=row.IdRol,
            nombre_completo=row.NombreCompleto,
            nombre_usuario=row.NombreUsuario,
            contrasena_hash=row.ContrasenaHash,
            activo=bool(row.Activo),
            nombre_rol=row.NombreRol,
            fecha_creacion=row.FechaCreacion,
        )

    def get_by_id(self, id_usuario: int) -> Optional[Usuario]:
        sql = """
            SELECT u.IdUsuario, u.IdRol, u.NombreCompleto, u.NombreUsuario, 
                   u.ContrasenaHash, u.Activo, r.NombreRol, u.FechaCreacion
            FROM dbo.Usuarios u
            JOIN dbo.Roles r ON u.IdRol = r.IdRol
            WHERE u.IdUsuario = ?;
        """
        row = self.fetch_one(sql, (id_usuario,))
        if not row:
            return None
        return Usuario(
            id_usuario=row.IdUsuario,
            id_rol=row.IdRol,
            nombre_completo=row.NombreCompleto,
            nombre_usuario=row.NombreUsuario,
            contrasena_hash=row.ContrasenaHash,
            activo=bool(row.Activo),
            nombre_rol=row.NombreRol,
            fecha_creacion=row.FechaCreacion,
        )

    def list_all(self) -> List[Usuario]:
        sql = """
            SELECT u.IdUsuario, u.IdRol, u.NombreCompleto, u.NombreUsuario, 
                   u.ContrasenaHash, u.Activo, r.NombreRol, u.FechaCreacion
            FROM dbo.Usuarios u
            JOIN dbo.Roles r ON u.IdRol = r.IdRol
            ORDER BY u.NombreUsuario;
        """
        rows = self.fetch_all(sql)
        return [
            Usuario(
                id_usuario=r.IdUsuario,
                id_rol=r.IdRol,
                nombre_completo=r.NombreCompleto,
                nombre_usuario=r.NombreUsuario,
                contrasena_hash=r.ContrasenaHash,
                activo=bool(r.Activo),
                nombre_rol=r.NombreRol,
                fecha_creacion=r.FechaCreacion,
            )
            for r in rows
        ]

    def create(self, usuario: Usuario, plain_password: str) -> int:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")
        sql = """
            INSERT INTO dbo.Usuarios (NombreCompleto, NombreUsuario, ContrasenaHash, IdRol, Activo)
            VALUES (?, ?, ?, ?, ?)
        """
        return self.execute_scalar_insert(
            sql,
            (usuario.nombre_completo, usuario.nombre_usuario, hashed, usuario.id_rol, int(usuario.activo)),
        )

    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        """Verifica una contraseña contra el hash de la base de datos (con soporte fallback)."""
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8"), stored_hash.encode("utf-8"))
        except Exception:
            # Fallback en caso de que en la BD exista una clave legacy sin hashear
            return plain_password == stored_hash
