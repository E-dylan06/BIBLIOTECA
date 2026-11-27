import sys
import tkinter.messagebox as mb
import customtkinter as ctk
from config.database import db
from views.login_view import LoginView
from views.main_window import MainWindow


class AppLauncher:
    """Orquestador de ciclo de vida de la aplicación de escritorio."""

    def __init__(self):
        # Configuración estética global
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

    def run(self):
        # 1. Verificar conectividad a SQL Server antes de abrir la interfaz
        connected, msg = db.test_connection()
        if not connected:
            # Crear una ventana raíz temporal para mostrar el error si falla la BD
            root = ctk.CTk()
            root.withdraw()
            mb.showerror(
                "Error Crítico de Base de Datos",
                f"No fue posible conectar con Microsoft SQL Server.\n\n"
                f"Detalle: {msg}\n\n"
                f"Por favor revise los parámetros de configuración en el archivo '.env'.",
            )
            root.destroy()
            sys.exit(1)

        # 2. Iniciar flujo con LoginView
        self.show_login()

    def show_login(self):
        login_view = LoginView(on_login_success=self.show_main_window)
        login_view.mainloop()

    def show_main_window(self, usuario):
        main_win = MainWindow(usuario=usuario, on_logout=self.show_login)
        main_win.mainloop()


if __name__ == "__main__":
    launcher = AppLauncher()
    launcher.run()
