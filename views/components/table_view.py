import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, List, Dict, Any
import customtkinter as ctk
import pandas as pd


class TableView(ctk.CTkFrame):
    """
    Componente reutilizable que combina ttk.Treeview con el estilo moderno de CustomTkinter.
    Incluye barras de desplazamiento, formato de columnas, carga directa desde pandas DataFrame
    y callbacks de selección.
    """

    def __init__(
        self,
        master,
        columns: Optional[List[str]] = None,
        on_select: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_double_click: Optional[Callable[[Dict[str, Any]], None]] = None,
        **kwargs,
    ):
        super().__init__(master, **kwargs)
        self.on_select = on_select
        self.on_double_click = on_double_click
        self.columns = columns or []
        self._current_df: Optional[pd.DataFrame] = None

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Configuración estética de la cabecera y filas
        self.style.configure(
            "Custom.Treeview",
            background="#2B2B2B",
            foreground="#E1E1E1",
            fieldbackground="#2B2B2B",
            rowheight=32,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        self.style.configure(
            "Custom.Treeview.Heading",
            background="#1F4E79",
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 8),
        )
        self.style.map(
            "Custom.Treeview.Heading",
            background=[("active", "#153655")],
        )
        self.style.map(
            "Custom.Treeview",
            background=[("selected", "#2A5B84")],
            foreground=[("selected", "#FFFFFF")],
        )

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self,
            columns=self.columns,
            show="headings",
            style="Custom.Treeview",
            selectmode="browse",
        )
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(2, 0), pady=2)

        # Scrollbar Vertical
        self.vsb = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview)
        self.vsb.grid(row=0, column=1, sticky="ns", padx=(0, 2), pady=2)
        self.tree.configure(yscrollcommand=self.vsb.set)

        # Scrollbar Horizontal
        self.hsb = ctk.CTkScrollbar(self, orientation="horizontal", command=self.tree.xview)
        self.hsb.grid(row=1, column=0, sticky="ew", padx=2, pady=(0, 2))
        self.tree.configure(xscrollcommand=self.hsb.set)

        # Configurar columnas si se especificaron
        for col in self.columns:
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, anchor="w", width=120, minwidth=60)

        # Configurar tags para filas alternas y estados
        self.tree.tag_configure("even", background="#242424")
        self.tree.tag_configure("odd", background="#2B2B2B")
        self.tree.tag_configure("disponible", foreground="#6EE7B7")
        self.tree.tag_configure("prestado", foreground="#FCD34D")
        self.tree.tag_configure("vencido", foreground="#FCA5A5")

        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Double-1>", self._on_tree_double_click)

    def load_dataframe(self, df: pd.DataFrame, col_widths: Optional[Dict[str, int]] = None):
        """Carga los datos de un DataFrame en la tabla."""
        self._current_df = df.copy() if df is not None else pd.DataFrame()
        self.clear()

        if self._current_df.empty:
            self.tree["columns"] = []
            return

        cols = list(self._current_df.columns)
        self.tree["columns"] = cols

        for col in cols:
            self.tree.heading(col, text=col, anchor="center")
            width = 130
            anchor = "w"
            if col_widths and col in col_widths:
                width = col_widths[col]
            elif col in ("N°", "#"):
                width = 55
                anchor = "center"
            elif "ID" in col.upper():
                width = 70
                anchor = "center"
            elif "DNI" in col.upper():
                width = 90
                anchor = "center"
            elif col in ("TotalEjemplaresFisicos", "Disponibles", "Prestados", "NoOperativos"):
                width = 95
                anchor = "center"
            elif "TITULO" in col.upper() or "LIBRO" in col.upper():
                width = 240
            elif "AUTOR" in col.upper():
                width = 180
            elif "EDICION" in col.upper() or "ISBN" in col.upper():
                width = 130
            self.tree.column(col, width=width, anchor=anchor)

        for idx, row in self._current_df.iterrows():
            tag = "even" if idx % 2 == 0 else "odd"
            vals = ["" if pd.isna(v) else str(v) for v in row]
            self.tree.insert("", "end", values=vals, tags=(tag,))

    def clear(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def get_selected_row(self) -> Optional[Dict[str, Any]]:
        """Retorna un diccionario con los valores de la fila seleccionada."""
        selected = self.tree.selection()
        if not selected:
            return None
        item = self.tree.item(selected[0])
        values = item.get("values", [])
        cols = self.tree["columns"]
        return dict(zip(cols, values))

    def _on_tree_select(self, event):
        if self.on_select:
            data = self.get_selected_row()
            if data:
                self.on_select(data)

    def _on_tree_double_click(self, event):
        if self.on_double_click:
            data = self.get_selected_row()
            if data:
                self.on_double_click(data)
