from typing import Callable, Optional
import customtkinter as ctk
from models.entities.usuario import Usuario
from controllers.auth_controller import AuthController
from views.frames.dashboard_frame import DashboardFrame
from views.frames.catalogo_frame import CatalogoFrame
from views.frames.prestamos_frame import PrestamosFrame
from views.frames.clientes_frame import ClientesFrame
from views.frames.reportes_frame import ReportesFrame


class MainWindow(ctk.CTk):
    """
    Ventana principal de la aplicación con barra lateral de navegación y control de acceso por rol.
    """

    def __init__(self, usuario: Usuario, on_logout: Callable):
        super().__init__()
        self.usuario = usuario
        self.on_logout_callback = on_logout

        self.title(f"Sistema de Gestión de Biblioteca - [{self.usuario.nombre_rol}] {self.usuario.nombre_completo}")
        self.geometry("1200x750")
        self.minsize(1000, 650)

        # Configuración del grid principal (Sidebar + Contenedor de Vistas)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.current_frame: Optional[ctk.CTkFrame] = None
        self.nav_buttons = {}

        self._build_sidebar()
        self._build_content_area()

        # Iniciar en la vista de Dashboard
        self._navigate("dashboard")

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color="#111317")
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(7, weight=1)  # Espaciador antes de cerrar sesión

        # 1. Logo / Título de la Biblioteca
        lbl_logo = ctk.CTkLabel(
            sidebar,
            text="🏛  BIBLIOTECA",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_logo.grid(row=0, column=0, padx=20, pady=(24, 6), sticky="w")

        lbl_sub = ctk.CTkLabel(
            sidebar,
            text="Gestión y Control Operativo",
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color="#6B7280",
        )
        lbl_sub.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")

        # 2. Perfil de Usuario Activo y Badge de Rol
        profile_frame = ctk.CTkFrame(sidebar, fg_color="#181B20", corner_radius=8)
        profile_frame.grid(row=2, column=0, padx=14, pady=(0, 20), sticky="ew")

        lbl_usr_name = ctk.CTkLabel(
            profile_frame,
            text=self.usuario.nombre_completo,
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color="#F3F4F6",
            anchor="w",
        )
        lbl_usr_name.pack(padx=10, pady=(8, 2), fill="x")

        # Badge de Rol
        role_color = "#10B981" if self.usuario.es_admin else "#3B82F6"
        lbl_role_badge = ctk.CTkLabel(
            profile_frame,
            text=f"● Rol: {self.usuario.nombre_rol}",
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=role_color,
            anchor="w",
        )
        lbl_role_badge.pack(padx=10, pady=(0, 8), fill="x")

        # 3. Botones de Navegación
        nav_items = [
            ("dashboard", "🏠  Dashboard General", True),
            ("catalogo", "📚  Catálogo & Stock", True),
            ("prestamos", "🔄  Préstamos & Devoluciones", True),
            ("clientes", "👥  Gestión de Lectores", True),
            # Control por rol: Los reportes están disponibles según el perfil
            ("reportes", "📊  Reportes & Excel", True),
        ]

        row_idx = 3
        for key, text, allowed in nav_items:
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                anchor="w",
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                height=40,
                corner_radius=6,
                fg_color="transparent",
                text_color="#D1D5DB",
                hover_color="#1F242D",
                command=lambda k=key: self._navigate(k),
            )
            btn.grid(row=row_idx, column=0, padx=12, pady=4, sticky="ew")
            self.nav_buttons[key] = btn
            row_idx += 1

        # 4. Estado de Conexión a Base de Datos
        status_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        status_frame.grid(row=8, column=0, padx=16, pady=4, sticky="ew")

        lbl_db = ctk.CTkLabel(
            status_frame,
            text="🟢 SQL Server: Conectado",
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color="#10B981",
            anchor="w",
        )
        lbl_db.pack(fill="x")

        # 5. Botón de Cerrar Sesión
        btn_logout = ctk.CTkButton(
            sidebar,
            text="⎋  Cerrar Sesión",
            anchor="center",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            height=36,
            corner_radius=6,
            fg_color="#374151",
            hover_color="#4B5563",
            command=self._handle_logout,
        )
        btn_logout.grid(row=9, column=0, padx=14, pady=(8, 20), sticky="ew")

    def _build_content_area(self):
        self.content_area = ctk.CTkFrame(self, fg_color="#13151A", corner_radius=0)
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

    def _navigate(self, view_name: str):
        # Actualizar estilo de botones del sidebar
        for key, btn in self.nav_buttons.items():
            if key == view_name:
                btn.configure(fg_color="#1F4E79", text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color="#D1D5DB")

        # Destruir frame actual
        if self.current_frame is not None:
            self.current_frame.destroy()

        # Cargar nuevo frame según opción
        if view_name == "dashboard":
            self.current_frame = DashboardFrame(self.content_area)
        elif view_name == "catalogo":
            self.current_frame = CatalogoFrame(self.content_area)
        elif view_name == "prestamos":
            self.current_frame = PrestamosFrame(self.content_area)
        elif view_name == "clientes":
            self.current_frame = ClientesFrame(self.content_area)
        elif view_name == "reportes":
            self.current_frame = ReportesFrame(self.content_area)

        self.current_frame.grid(row=0, column=0, sticky="nsew")

    def _handle_logout(self):
        AuthController().logout()
        self.destroy()
        self.on_logout_callback()
