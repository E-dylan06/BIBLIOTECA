from typing import Optional, Tuple
from models.entities.usuario import Usuario
from models.dao.usuario_dao import UsuarioDAO


class AuthController:
    """Controlador de autenticación y sesión de usuario activo."""
    _current_user: Optional[Usuario] = None

    def __init__(self):
        self.usuario_dao = UsuarioDAO()

    @classmethod
    def get_current_user(cls) -> Optional[Usuario]:
        return cls._current_user

    @classmethod
    def set_current_user(cls, user: Optional[Usuario]):
        cls._current_user = user

    def login(self, username: str, password: str) -> Tuple[bool, Optional[Usuario], str]:
        username = (username or "").strip()
        password = (password or "").strip()

        if not username or not password:
            return False, None, "Debe ingresar tanto el usuario como la contraseña."

        usuario = self.usuario_dao.get_by_username(username)
        if not usuario:
            return False, None, "Usuario o contraseña incorrectos."

        if not usuario.activo:
            return False, None, "El usuario se encuentra inactivo. Contacte al administrador."

        if not self.usuario_dao.verify_password(password, usuario.contrasena_hash):
            return False, None, "Usuario o contraseña incorrectos."

        # Guardar en sesión
        AuthController.set_current_user(usuario)
        return True, usuario, f"Bienvenido/a, {usuario.nombre_completo} ({usuario.nombre_rol})"

    def logout(self):
        AuthController.set_current_user(None)

    def es_admin(self) -> bool:
        u = self.get_current_user()
        return u.es_admin if u else False

    def es_bibliotecario(self) -> bool:
        u = self.get_current_user()
        return u.es_bibliotecario if u else False
