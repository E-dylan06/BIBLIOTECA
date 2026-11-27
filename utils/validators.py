import re
from typing import Tuple


class Validators:
    """Utilidades de validación para entradas de usuario y reglas previas."""

    @staticmethod
    def validate_dni(dni: str) -> Tuple[bool, str]:
        """Valida formato de DNI peruano (8 dígitos numéricos)."""
        dni = (dni or "").strip()
        if not dni:
            return False, "El DNI es obligatorio."
        if not re.match(r"^\d{8}$", dni):
            return False, "El DNI debe contener exactamente 8 dígitos numéricos."
        return True, ""

    @staticmethod
    def validate_required(text: str, field_name: str) -> Tuple[bool, str]:
        """Valida que un campo de texto no esté vacío."""
        if not text or not text.strip():
            return False, f"El campo '{field_name}' no puede estar vacío."
        return True, ""

    @staticmethod
    def validate_isbn(isbn: str) -> Tuple[bool, str]:
        """Valida formato general de ISBN (10 o 13 caracteres con posibles guiones)."""
        isbn = (isbn or "").strip()
        if not isbn:
            return False, "El ISBN es obligatorio."
        clean = isbn.replace("-", "").replace(" ", "")
        if len(clean) not in (10, 13) or not re.match(r"^[0-9Xx]+$", clean):
            return False, "El ISBN debe tener 10 o 13 dígitos válidos."
        return True, ""

    @staticmethod
    def validate_positive_int(value_str: str, field_name: str) -> Tuple[bool, str]:
        """Valida que el valor sea un entero positivo mayor a cero."""
        try:
            val = int(value_str)
            if val <= 0:
                return False, f"El campo '{field_name}' debe ser mayor a cero."
            return True, ""
        except (ValueError, TypeError):
            return False, f"El campo '{field_name}' debe ser un número entero válido."

    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """Valida formato de correo electrónico si fue ingresado."""
        if not email or not email.strip():
            return True, ""  # Opcional
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(pattern, email.strip()):
            return False, "El correo electrónico tiene un formato no válido."
        return True, ""
