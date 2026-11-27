import math
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, List, Dict, Any
import customtkinter as ctk
import pandas as pd


class TableView(ctk.CTkFrame):
    """
    Componente avanzado de tabla de datos que combina ttk.Treeview con CustomTkinter.
    Incluye:
    - Paginación integrada automática (« Anterior, Siguiente », selector de filas por pág.)
    - Contador consecutivo continuo 'N°'
    - Capacidad de ocultar columnas técnicas (como IDs) manteniendo acceso completo en get_selected_row()
    - Resaltado condicional por estado y temas claro/oscuro
    """

    def __init__(
        self,
        master,
        columns: Optional[List[str]] = None,
        on_select: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_double_click: Optional[Callable[[Dict[str, Any]], None]] = None,
        enable_pagination: bool = True,
        default_page_size: int = 10,
        **kwargs,
    ):
        super().__init__(master, **kwargs)
        self.on_select = on_select
        self.on_double_click = on_double_click
        self.columns = columns or []
        self.enable_pagination = enable_pagination

        # Variables de paginación
        self._full_df: Optional[pd.DataFrame] = None
        self._current_page: int = 1
        self._page_size: int = default_page_size
        self._hide_columns: List[str] = []
        self._col_widths: Optional[Dict[str, int]] = None
        self._item_to_full_row: Dict[str, Dict[str, Any]] = {}

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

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

        # 1. Contenedor de Treeview + Scrollbars
        table_container = ctk.CTkFrame(self, fg_color="transparent")
        table_container.grid(row=0, column=0, sticky="nsew")
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_container,
            columns=self.columns,
            show="headings",
            style="Custom.Treeview",
            selectmode="browse",
        )
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(2, 0), pady=2)

        # Scrollbar Vertical
        self.vsb = ctk.CTkScrollbar(table_container, orientation="vertical", command=self.tree.yview)
        self.vsb.grid(row=0, column=1, sticky="ns", padx=(0, 2), pady=2)
        self.tree.configure(yscrollcommand=self.vsb.set)

        # Scrollbar Horizontal
        self.hsb = ctk.CTkScrollbar(table_container, orientation="horizontal", command=self.tree.xview)
        self.hsb.grid(row=1, column=0, sticky="ew", padx=2, pady=(0, 2))
        self.tree.configure(xscrollcommand=self.hsb.set)

        # Tags para filas
        self.tree.tag_configure("even", background="#242424")
        self.tree.tag_configure("odd", background="#2B2B2B")

        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Double-1>", self._on_tree_double_click)

        # 2. Barra de Paginación (si está habilitada)
        if self.enable_pagination:
            self._build_pagination_bar()

    def _build_pagination_bar(self):
        self.pag_frame = ctk.CTkFrame(self, fg_color="#14171C", corner_radius=6, height=42)
        self.pag_frame.grid(row=1, column=0, sticky="ew", padx=2, pady=(4, 2))
        self.pag_frame.grid_columnconfigure(0, weight=1)

        # Información izquierda: "Mostrando X - Y de Z registros"
        self.lbl_page_info = ctk.CTkLabel(
            self.pag_frame,
            text="Mostrando 0 de 0 registros",
            font=ctk.CTkFont(size=11),
            text_color="#9CA3AF",
        )
        self.lbl_page_info.grid(row=0, column=0, sticky="w", padx=12, pady=6)

        # Controles derecha
        controls_right = ctk.CTkFrame(self.pag_frame, fg_color="transparent")
        controls_right.grid(row=0, column=1, sticky="e", padx=8, pady=4)

        ctk.CTkLabel(
            controls_right,
            text="Filas por pág:",
            font=ctk.CTkFont(size=11),
            text_color="#9CA3AF",
        ).pack(side="left", padx=(0, 4))

        self.cb_page_size = ctk.CTkComboBox(
            controls_right,
            values=["5", "10", "20", "50"],
            width=70,
            height=28,
            state="readonly",
            command=self._on_page_size_changed,
        )
        self.cb_page_size.set(str(self._page_size))
        self.cb_page_size.pack(side="left", padx=(0, 10))

        self.btn_first = ctk.CTkButton(
            controls_right,
            text="«",
            width=30,
            height=28,
            fg_color="#1F4E79",
            hover_color="#153655",
            command=lambda: self._go_to_page(1),
        )
        self.btn_first.pack(side="left", padx=2)

        self.btn_prev = ctk.CTkButton(
            controls_right,
            text="‹ Anterior",
            width=80,
            height=28,
            fg_color="#1F4E79",
            hover_color="#153655",
            command=lambda: self._change_page(-1),
        )
        self.btn_prev.pack(side="left", padx=2)

        self.lbl_page_number = ctk.CTkLabel(
            controls_right,
            text="Pág. 1 de 1",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#FFFFFF",
        )
        self.lbl_page_number.pack(side="left", padx=8)

        self.btn_next = ctk.CTkButton(
            controls_right,
            text="Siguiente ›",
            width=80,
            height=28,
            fg_color="#1F4E79",
            hover_color="#153655",
            command=lambda: self._change_page(1),
        )
        self.btn_next.pack(side="left", padx=2)

        self.btn_last = ctk.CTkButton(
            controls_right,
            text="»",
            width=30,
            height=28,
            fg_color="#1F4E79",
            hover_color="#153655",
            command=self._go_to_last_page,
        )
        self.btn_last.pack(side="left", padx=2)

    def load_dataframe(
        self,
        df: pd.DataFrame,
        hide_columns: Optional[List[str]] = None,
        col_widths: Optional[Dict[str, int]] = None,
        reset_page: bool = True,
    ):
        """
        Carga un DataFrame. Si la paginación está activa, aplica el slice por página,
        oculta columnas técnicas y añade la columna 'N°' consecutiva continua.
        """
        self._full_df = df.copy() if df is not None else pd.DataFrame()
        self._hide_columns = hide_columns or []
        self._col_widths = col_widths

        if reset_page:
            self._current_page = 1

        self._render_current_view()

    def _render_current_view(self):
        self.clear()
        self._item_to_full_row.clear()

        if self._full_df is None or self._full_df.empty:
            self.tree["columns"] = []
            if self.enable_pagination:
                self.lbl_page_info.configure(text="Mostrando 0 de 0 registros")
                self.lbl_page_number.configure(text="Pág. 0 de 0")
                self.btn_first.configure(state="disabled")
                self.btn_prev.configure(state="disabled")
                self.btn_next.configure(state="disabled")
                self.btn_last.configure(state="disabled")
            return

        total_rows = len(self._full_df)

        if self.enable_pagination:
            total_pages = max(1, math.ceil(total_rows / self._page_size))
            if self._current_page > total_pages:
                self._current_page = total_pages
            elif self._current_page < 1:
                self._current_page = 1

            start_idx = (self._current_page - 1) * self._page_size
            end_idx = min(start_idx + self._page_size, total_rows)

            df_slice = self._full_df.iloc[start_idx:end_idx].copy()
            consecutivos = list(range(start_idx + 1, end_idx + 1))
        else:
            start_idx = 0
            end_idx = total_rows
            df_slice = self._full_df.copy()
            consecutivos = list(range(1, total_rows + 1))

        # Guardar copia completa de filas mapeadas por su consecutivo para get_selected_row
        row_dicts = df_slice.to_dict(orient="records")

        # Quitar columnas a ocultar
        for col in self._hide_columns:
            if col in df_slice.columns:
                df_slice = df_slice.drop(columns=[col])

        # Insertar contador consecutivo al inicio
        if "N°" not in df_slice.columns:
            df_slice.insert(0, "N°", consecutivos)

        # Configurar cabeceras de columnas
        visible_cols = list(df_slice.columns)
        self.tree["columns"] = visible_cols

        for col in visible_cols:
            self.tree.heading(col, text=col, anchor="center")
            width = 130
            anchor = "w"
            if self._col_widths and col in self._col_widths:
                width = self._col_widths[col]
            elif col in ("N°", "#"):
                width = 50
                anchor = "center"
            elif "ID" in col.upper():
                width = 70
                anchor = "center"
            elif "DNI" in col.upper():
                width = 90
                anchor = "center"
            elif col in ("TotalEjemplaresFisicos", "Disponibles", "Prestados", "NoOperativos", "Total Copias"):
                width = 95
                anchor = "center"
            elif "TITULO" in col.upper() or "LIBRO" in col.upper():
                width = 240
            elif "AUTOR" in col.upper():
                width = 180
            elif "EDICION" in col.upper() or "ISBN" in col.upper():
                width = 130
            self.tree.column(col, width=width, anchor=anchor)

        # Insertar filas
        for idx, (_, row) in enumerate(df_slice.iterrows()):
            tag = "even" if idx % 2 == 0 else "odd"
            vals = ["" if pd.isna(v) else str(v) for v in row]
            item_id = self.tree.insert("", "end", values=vals, tags=(tag,))
            # Guardamos la fila completa original (incluyendo IDs ocultos)
            if idx < len(row_dicts):
                full_data = row_dicts[idx].copy()
                full_data["N°"] = consecutivos[idx]
                self._item_to_full_row[item_id] = full_data

        # Actualizar paginador si está activo
        if self.enable_pagination:
            self.lbl_page_info.configure(
                text=f"Mostrando {start_idx + 1} - {end_idx} de {total_rows} registros"
            )
            self.lbl_page_number.configure(text=f"Pág. {self._current_page} de {total_pages}")
            self.btn_first.configure(state="normal" if self._current_page > 1 else "disabled")
            self.btn_prev.configure(state="normal" if self._current_page > 1 else "disabled")
            self.btn_next.configure(state="normal" if self._current_page < total_pages else "disabled")
            self.btn_last.configure(state="normal" if self._current_page < total_pages else "disabled")

    def _change_page(self, delta: int):
        self._current_page += delta
        self._render_current_view()

    def _go_to_page(self, page: int):
        self._current_page = page
        self._render_current_view()

    def _go_to_last_page(self):
        if self._full_df is not None and not self._full_df.empty:
            total_pages = max(1, math.ceil(len(self._full_df) / self._page_size))
            self._current_page = total_pages
            self._render_current_view()

    def _on_page_size_changed(self, new_size_str: str):
        try:
            self._page_size = int(new_size_str)
            self._current_page = 1
            self._render_current_view()
        except ValueError:
            pass

    def clear(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def get_selected_row(self) -> Optional[Dict[str, Any]]:
        """
        Retorna los valores de la fila seleccionada.
        Si la fila contiene IDs ocultos en la vista visual, estos se incluyen
        automáticamente en el diccionario retornado para que las acciones funcionen.
        """
        selected = self.tree.selection()
        if not selected:
            return None
        item_id = selected[0]
        if item_id in self._item_to_full_row:
            return self._item_to_full_row[item_id]

        # Fallback a columnas visibles del treeview
        item = self.tree.item(item_id)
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
