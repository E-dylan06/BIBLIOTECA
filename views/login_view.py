from typing import Callable, Optional
import customtkinter as ctk
from controllers.auth_controller import AuthController


class LoginView(ctk.CTk):
    """Ventana de inicio de sesión con validación de credenciales en SQL Server (bcrypt)."""

    def __init__(self, on_login_success: Callable):
        super().__init__()
        self.on_login_success = on_login_success
        self.auth_ctrl = AuthController()

        self.title("Sistema de Gestión de Biblioteca - Iniciar Sesión")
        self.geometry("420x540")
        self.resizable(False, False)

        # Centrar en pantalla
        self.eval("tk::PlaceWindow . center")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._build_ui()

    def _build_ui(self):
        # Contenedor central
        card = ctk.CTkFrame(self, corner_radius=12, fg_color="#181B20")
        card.pack(fill="both", expand=True, padx=24, pady=24)
        card.grid_columnconfigure(0, weight=1)

        # Icono / Emblema institucional
        lbl_icon = ctk.CTkLabel(
            card,
            text="🏛",
            font=ctk.CTkFont(size=48),
        )
        lbl_icon.pack(pady=(28, 4))

        # Título
        lbl_title = ctk.CTkLabel(
            card,
            text="SISTEMA DE BIBLIOTECA",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_title.pack(pady=(0, 2))

        lbl_subtitle = ctk.CTkLabel(
            card,
            text="Acceso de Personal Autorizado",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#9CA3AF",
        )
        lbl_subtitle.pack(pady=(0, 20))

        # Formulario
        form_frame = ctk.CTkFrame(card, fg_color="transparent")
        form_frame.pack(fill="x", padx=28)

        # Usuario
        ctk.CTkLabel(form_frame, text="Usuario", anchor="w", font=ctk.CTkFont(weight="bold", size=11)).pack(
            fill="x", pady=(4, 2)
        )
        self.entry_user = ctk.CTkEntry(
            form_frame,
            placeholder_text="Nombre de usuario (ej. admin)",
            height=38,
            font=ctk.CTkFont(size=12),
        )
        self.entry_user.pack(fill="x", pady=(0, 10))
        self.entry_user.insert(0, "admin")

        # Contraseña
        ctk.CTkLabel(form_frame, text="Contraseña", anchor="w", font=ctk.CTkFont(weight="bold", size=11)).pack(
            fill="x", pady=(4, 2)
        )
        self.entry_pass = ctk.CTkEntry(
            form_frame,
            placeholder_text="Contraseña",
            show="•",
            height=38,
            font=ctk.CTkFont(size=12),
        )
        self.entry_pass.pack(fill="x", pady=(0, 12))
        self.entry_pass.insert(0, "admin123")
        self.entry_pass.bind("<Return>", lambda e: self._handle_login())

        # Etiqueta para mensajes de error
        self.lbl_msg = ctk.CTkLabel(
            form_frame,
            text="",
            text_color="#EF4444",
            font=ctk.CTkFont(size=11),
            wraplength=300,
        )
        self.lbl_msg.pack(pady=(0, 10))

        # Botón Ingresar
        self.btn_login = ctk.CTkButton(
            form_frame,
            text="Iniciar Sesión",
            command=self._handle_login,
            height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#1F4E79",
            hover_color="#153655",
        )
        self.btn_login.pack(fill="x", pady=(0, 16))

        # Pie de página informativo
        lbl_footer = ctk.CTkLabel(
            card,
            text="SQL Server • T-SQL 3FN • Bcrypt Security",
            font=ctk.CTkFont(family="Segoe UI", size=9),
            text_color="#4B5563",
        )
        lbl_footer.pack(side="bottom", pady=12)

    def _handle_login(self):
        self.lbl_msg.configure(text="")
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()

        self.btn_login.configure(state="disabled", text="Verificando...")
        self.update_idletasks()

        ok, usuario, msg = self.auth_ctrl.login(user, pwd)
        self.btn_login.configure(state="normal", text="Iniciar Sesión")

        if ok and usuario:
            self.destroy()
            self.on_login_success(usuario)
        else:
            self.lbl_msg.configure(text=msg)
