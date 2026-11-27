from typing import Any, Optional
import customtkinter as ctk


class StatCard(ctk.CTkFrame):
    """Tarjeta métrica visual estilizada para el Dashboard de KPIs."""

    def __init__(
        self,
        master,
        title: str,
        value: str = "0",
        subtitle: str = "",
        accent_color: str = "#3B82F6",
        **kwargs,
    ):
        super().__init__(master, corner_radius=10, fg_color="#1E232A", **kwargs)
        self.accent_color = accent_color

        self.grid_columnconfigure(0, weight=1)

        # Barra decorativa de acento superior
        self.bar = ctk.CTkFrame(self, height=4, fg_color=accent_color, corner_radius=2)
        self.bar.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 10))

        # Título
        self.lbl_title = ctk.CTkLabel(
            self,
            text=title.upper(),
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color="#9CA3AF",
            anchor="w",
        )
        self.lbl_title.grid(row=1, column=0, sticky="w", padx=16, pady=(0, 4))

        # Valor numérico principal
        self.lbl_value = ctk.CTkLabel(
            self,
            text=str(value),
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color="#FFFFFF",
            anchor="w",
        )
        self.lbl_value.grid(row=2, column=0, sticky="w", padx=16, pady=(0, 4))

        # Subtítulo explicativo
        self.lbl_sub = ctk.CTkLabel(
            self,
            text=subtitle,
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color="#6B7280",
            anchor="w",
        )
        self.lbl_sub.grid(row=3, column=0, sticky="w", padx=16, pady=(0, 12))

    def update_value(self, value: Any, subtitle: str = None):
        self.lbl_value.configure(text=str(value))
        if subtitle is not None:
            self.lbl_sub.configure(text=subtitle)
