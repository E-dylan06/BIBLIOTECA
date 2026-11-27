import os
from tkinter import filedialog
from datetime import datetime
import customtkinter as ctk
import pandas as pd
from controllers.reporte_controller import ReporteController
from views.components.table_view import TableView
from views.components.alerts import Alerts
from views.components.searchable_combobox import SearchableComboBox


class ReportesFrame(ctk.CTkFrame):
    """Generación de reportes administrativos, filtros en memoria con Pandas y exportación a Excel."""

    REPORTES_MAP = {
        "Catálogo General y Stock de Ejemplares": "catalogo",
        "Préstamos Activos y en Curso": "prestamos_activos",
        "Reporte de Morosidad y Préstamos Vencidos": "morosidad",
        "Inventario Físico Detallado por Ejemplar": "inventario_fisico",
    }

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.reporte_ctrl = ReporteController()
        self._df_actual = pd.DataFrame()

        self._build_ui()
        self._cargar_reporte_seleccionado()

    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Cabecera y Botón de Exportación
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        header.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(
            header,
            text="Generador de Reportes y Analítica Institucional",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_title.grid(row=0, column=0, sticky="w")

        self.btn_exportar = ctk.CTkButton(
            header,
            text="📊 Exportar a Excel (.xlsx)",
            command=self._exportar_excel,
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            font=ctk.CTkFont(weight="bold"),
        )
        self.btn_exportar.grid(row=0, column=1, sticky="e")

        # 2. Selector de Reporte y Filtro Rápido en Memoria
        controls = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=8)
        controls.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))
        controls.grid_columnconfigure(3, weight=1)

        lbl_tipo = ctk.CTkLabel(controls, text="Tipo de Reporte:", font=ctk.CTkFont(weight="bold"))
        lbl_tipo.grid(row=0, column=0, padx=(12, 4), pady=10)

        self.cb_reporte = SearchableComboBox(
            controls,
            values=list(self.REPORTES_MAP.keys()),
            command=lambda v: self._cargar_reporte_seleccionado(),
            width=320,
            placeholder_text="Escriba o seleccione reporte...",
        )
        self.cb_reporte.grid(row=0, column=1, padx=4, pady=10)
        self.cb_reporte.set("Catálogo General y Stock de Ejemplares")

        lbl_filter = ctk.CTkLabel(controls, text="Filtro Rápido:", font=ctk.CTkFont(weight="bold"))
        lbl_filter.grid(row=0, column=2, padx=(16, 4), pady=10)

        self.entry_filter = ctk.CTkEntry(
            controls,
            placeholder_text="Filtrar datos en memoria con Pandas...",
            height=32,
        )
        self.entry_filter.grid(row=0, column=3, sticky="ew", padx=4, pady=10)
        self.entry_filter.bind("<KeyRelease>", lambda e: self._aplicar_filtro_memoria())

        self.lbl_stats = ctk.CTkLabel(
            controls,
            text="Registros: 0",
            font=ctk.CTkFont(size=11),
            text_color="#9CA3AF",
        )
        self.lbl_stats.grid(row=0, column=4, padx=(12, 16), pady=10)

        # 3. Vista Previa de Datos en Tabla
        preview_container = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=10)
        preview_container.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))
        preview_container.grid_rowconfigure(0, weight=1)
        preview_container.grid_columnconfigure(0, weight=1)

        self.table = TableView(preview_container, fg_color="transparent")
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    def _cargar_reporte_seleccionado(self):
        nombre_rep = self.cb_reporte.get()
        tipo_codigo = self.REPORTES_MAP.get(nombre_rep, "catalogo")
        self._df_actual = self.reporte_ctrl.get_dataframe_reporte(tipo_codigo)
        self.entry_filter.delete(0, "end")
        self._actualizar_tabla(self._df_actual)

    def _aplicar_filtro_memoria(self):
        query = self.entry_filter.get().strip().lower()
        if not query or self._df_actual.empty:
            self._actualizar_tabla(self._df_actual)
            return

        # Filtrado vectorial con Pandas en todas las columnas de texto
        mask = self._df_actual.astype(str).apply(
            lambda col: col.str.lower().str.contains(query, regex=False, na=False)
        ).any(axis=1)

        df_filtrado = self._df_actual[mask]
        self._actualizar_tabla(df_filtrado)

    def _actualizar_tabla(self, df: pd.DataFrame):
        self.table.load_dataframe(
            df,
            hide_columns=["ID Préstamo", "IdPrestamo", "IdEdicion", "IdCliente", "IdEjemplar"],
        )
        self.lbl_stats.configure(text=f"Total: {len(df)} registros")

    def _exportar_excel(self):
        if self._df_actual.empty:
            Alerts.show_warning("Reporte Vacío", "No hay datos disponibles para exportar.", self)
            return

        nombre_rep = self.cb_reporte.get()
        tipo_codigo = self.REPORTES_MAP.get(nombre_rep, "catalogo")
        fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_defecto = f"Reporte_{tipo_codigo}_{fecha_str}.xlsx"

        file_path = filedialog.asksaveasfilename(
            parent=self,
            title="Guardar Reporte Excel",
            initialfile=nombre_defecto,
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx"), ("Todos los archivos", "*.*")],
        )

        if not file_path:
            return

        ok, msg = self.reporte_ctrl.exportar_reporte_excel(tipo_codigo, file_path)
        if ok:
            Alerts.show_info("Exportación Exitosa", msg, self)
        else:
            Alerts.show_error("Error de Exportación", msg, self)
