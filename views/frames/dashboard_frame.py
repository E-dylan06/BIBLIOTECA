import customtkinter as ctk
from controllers.reporte_controller import ReporteController
from controllers.prestamo_controller import PrestamoController
from views.components.stat_card import StatCard
from views.components.table_view import TableView


class DashboardFrame(ctk.CTkFrame):
    """Vista de Panel de Control (Dashboard) con métricas clave (KPIs) y alertas de atrasos."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.reporte_ctrl = ReporteController()
        self.prestamo_ctrl = PrestamoController()

        self._build_ui()
        self.refresh_data()

    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Cabecera
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 12))
        header.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(
            header,
            text="Panel General de Control (KPIs)",
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_title.grid(row=0, column=0, sticky="w")

        btn_refresh = ctk.CTkButton(
            header,
            text="⟳ Actualizar Datos",
            width=140,
            command=self.refresh_data,
            fg_color="#1F4E79",
            hover_color="#153655",
        )
        btn_refresh.grid(row=0, column=1, sticky="e")

        # 2. Contenedor de Tarjetas KPI
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 16))
        for i in range(4):
            cards_frame.grid_columnconfigure(i, weight=1)

        self.card_disponibles = StatCard(
            cards_frame,
            title="Stock Disponible",
            value="0",
            subtitle="Copias listas para prestar",
            accent_color="#10B981",  # Verde esmeralda
        )
        self.card_disponibles.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")

        self.card_prestados = StatCard(
            cards_frame,
            title="Ejemplares Prestados",
            value="0",
            subtitle="En manos de lectores",
            accent_color="#F59E0B",  # Ámbar
        )
        self.card_prestados.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")

        self.card_atrasados = StatCard(
            cards_frame,
            title="Préstamos Vencidos",
            value="0",
            subtitle="Con retraso en devolución",
            accent_color="#EF4444",  # Rojo alerta
        )
        self.card_atrasados.grid(row=0, column=2, padx=6, pady=6, sticky="nsew")

        self.card_no_operativos = StatCard(
            cards_frame,
            title="No Operativos",
            value="0",
            subtitle="Dañados o en mantenimiento",
            accent_color="#8B5CF6",  # Púrpura
        )
        self.card_no_operativos.grid(row=0, column=3, padx=6, pady=6, sticky="nsew")

        # 3. Sección de Préstamos Activos Urgentes
        table_container = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=10)
        table_container.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))
        table_container.grid_rowconfigure(1, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        lbl_section = ctk.CTkLabel(
            table_container,
            text="Préstamos en Curso y Próximos a Vencer (Vista Rápida)",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color="#9CA3AF",
        )
        lbl_section.grid(row=0, column=0, sticky="w", padx=16, pady=(12, 8))

        self.table = TableView(table_container, fg_color="transparent")
        self.table.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    def refresh_data(self):
        # 1. Actualizar KPIs
        kpis = self.reporte_ctrl.get_dashboard_kpis()
        self.card_disponibles.update_value(kpis["disponibles"], f"De {kpis['total_ejemplares']} ejemplares totales")
        self.card_prestados.update_value(kpis["prestados"], f"{kpis['prestamos_activos']} préstamos en curso")
        self.card_atrasados.update_value(kpis["prestamos_atrasados"], "Requieren notificación al lector")
        self.card_no_operativos.update_value(kpis["no_operativos"], "Fuera de circulación")

        # 2. Cargar tabla de préstamos activos con paginación y ocultando Id técnico
        df = self.prestamo_ctrl.get_prestamos_activos_df()
        self.table.load_dataframe(df, hide_columns=["IdPrestamo"])
