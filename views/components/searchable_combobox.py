import tkinter as tk
from typing import Optional, Callable, List, Any
import customtkinter as ctk


class SearchableComboBox(ctk.CTkFrame):
    """
    Componente desplegable con búsqueda en tiempo real (SelectSearch / Autocomplete).
    Permite escribir para filtrar dinámicamente las opciones disponibles.
    Compatible con los métodos get(), set() y configure(values=...) de CTkComboBox.
    """

    def __init__(
        self,
        master,
        values: Optional[List[str]] = None,
        default_value: Optional[str] = None,
        command: Optional[Callable[[str], None]] = None,
        placeholder_text: str = "Buscar o seleccionar...",
        width: int = 240,
        height: int = 32,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", width=width, height=height, **kwargs)
        self._values: List[str] = list(values) if values else []
        self._filtered_values: List[str] = list(self._values)
        self.command = command
        self._placeholder = placeholder_text
        self._popup: Optional[ctk.CTkToplevel] = None
        self._active_index: int = -1
        self._item_buttons: List[ctk.CTkButton] = []

        self.grid_columnconfigure(0, weight=1)

        # Contenedor de Entrada + Botón Flecha
        self.entry_frame = ctk.CTkFrame(self, fg_color="#2B2B2B", corner_radius=6, border_width=1, border_color="#3F4246")
        self.entry_frame.grid(row=0, column=0, sticky="ew")
        self.entry_frame.grid_columnconfigure(0, weight=1)

        # Campo de Texto con búsqueda
        self.entry = ctk.CTkEntry(
            self.entry_frame,
            placeholder_text=self._placeholder,
            height=height,
            border_width=0,
            fg_color="transparent",
            font=ctk.CTkFont(size=12),
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=(6, 2))

        # Botón Flecha Dropdown
        self.btn_arrow = ctk.CTkButton(
            self.entry_frame,
            text="▾",
            width=26,
            height=height - 4,
            fg_color="transparent",
            hover_color="#374151",
            text_color="#9CA3AF",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._toggle_popup,
        )
        self.btn_arrow.grid(row=0, column=1, sticky="e", padx=(0, 4))

        # Eventos de teclado y foco
        self.entry.bind("<KeyRelease>", self._on_key_release)
        self.entry.bind("<FocusIn>", lambda e: self._show_popup())
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self.entry.bind("<Down>", self._on_arrow_down)
        self.entry.bind("<Up>", self._on_arrow_up)
        self.entry.bind("<Return>", self._on_enter)
        self.entry.bind("<Escape>", lambda e: self._close_popup())

        # Por defecto los campos de búsqueda inician LIMPIOS mostrando su placeholder.
        # Si se especifica default_value explícitamente, se establece aquí.
        if default_value is not None:
            self.set(default_value)

    def clear(self):
        """Limpia el campo de texto y restablece la lista de opciones."""
        self.entry.delete(0, "end")
        self._filtered_values = list(self._values)
        if self._popup and self._popup.winfo_exists():
            self._populate_popup_items()

    def configure(self, **kwargs):
        if "values" in kwargs:
            self._values = list(kwargs.pop("values"))
            self._filtered_values = list(self._values)
        if "command" in kwargs:
            self.command = kwargs.pop("command")
        if "state" in kwargs:
            state = kwargs.pop("state")
            self.entry.configure(state=state)
        super().configure(**kwargs)

    def get(self) -> str:
        return self.entry.get().strip()

    def set(self, value: str):
        self.entry.delete(0, "end")
        self.entry.insert(0, str(value))

    def _toggle_popup(self):
        if self._popup and self._popup.winfo_exists():
            self._close_popup()
        else:
            self.entry.focus_set()
            self._show_popup(show_all=True)

    def _show_popup(self, show_all: bool = False):
        if not self._values:
            return

        query = self.entry.get().strip().lower()
        if show_all or not query:
            self._filtered_values = list(self._values)
        else:
            self._filtered_values = [v for v in self._values if query in str(v).lower()]

        if not self._popup or not self._popup.winfo_exists():
            self._popup = ctk.CTkToplevel(self)
            self._popup.overrideredirect(True)
            self._popup.attributes("-topmost", True)
            self._popup.configure(fg_color="#181B20")

        self._position_popup()
        self._populate_popup_items()

    def _position_popup(self):
        if not self._popup or not self._popup.winfo_exists():
            return
        self.update_idletasks()
        x = self.entry_frame.winfo_rootx()
        y = self.entry_frame.winfo_rooty() + self.entry_frame.winfo_height() + 2
        width = max(self.entry_frame.winfo_width(), 200)
        height = min(max(len(self._filtered_values) * 32 + 8, 40), 200)
        self._popup.geometry(f"{width}x{height}+{x}+{y}")

    def _populate_popup_items(self):
        if not self._popup or not self._popup.winfo_exists():
            return

        for child in self._popup.winfo_children():
            child.destroy()

        self._item_buttons = []
        self._active_index = -1

        scroll = ctk.CTkScrollableFrame(self._popup, fg_color="#181B20", corner_radius=6)
        scroll.pack(fill="both", expand=True, padx=2, pady=2)

        if not self._filtered_values:
            lbl_empty = ctk.CTkLabel(
                scroll,
                text="Sin coincidencias",
                font=ctk.CTkFont(size=11, slant="italic"),
                text_color="#6B7280",
            )
            lbl_empty.pack(pady=8)
            return

        for idx, val in enumerate(self._filtered_values):
            btn = ctk.CTkButton(
                scroll,
                text=str(val),
                anchor="w",
                font=ctk.CTkFont(size=11),
                height=28,
                corner_radius=4,
                fg_color="transparent",
                hover_color="#1F4E79",
                text_color="#E5E7EB",
                command=lambda v=val: self._select_item(v),
            )
            btn.pack(fill="x", pady=1, padx=2)
            self._item_buttons.append(btn)

    def _select_item(self, value: str):
        self.set(value)
        self._close_popup()
        if self.command:
            self.command(value)

    def _on_key_release(self, event):
        if event.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            return
        self._show_popup(show_all=False)

    def _on_arrow_down(self, event):
        if not self._popup or not self._popup.winfo_exists():
            self._show_popup()
            return "break"

        if self._item_buttons:
            self._active_index = min(self._active_index + 1, len(self._item_buttons) - 1)
            self._highlight_active_item()
        return "break"

    def _on_arrow_up(self, event):
        if self._item_buttons:
            self._active_index = max(self._active_index - 1, 0)
            self._highlight_active_item()
        return "break"

    def _highlight_active_item(self):
        for idx, btn in enumerate(self._item_buttons):
            if idx == self._active_index:
                btn.configure(fg_color="#1F4E79", text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color="#E5E7EB")

    def _on_enter(self, event):
        if self._popup and self._popup.winfo_exists():
            if 0 <= self._active_index < len(self._filtered_values):
                self._select_item(self._filtered_values[self._active_index])
            elif self._filtered_values:
                self._select_item(self._filtered_values[0])
            return "break"

    def _on_focus_out(self, event):
        # Pequeño retraso para permitir registrar el clic en el botón del popup antes de destruirlo
        self.after(200, self._close_popup)

    def _close_popup(self):
        if self._popup and self._popup.winfo_exists():
            self._popup.destroy()
            self._popup = None
