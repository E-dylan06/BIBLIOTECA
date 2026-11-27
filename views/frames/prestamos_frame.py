import customtkinter as ctk
from datetime import date, timedelta
from controllers.prestamo_controller import PrestamoController
from controllers.catalogo_controller import CatalogoController
from controllers.cliente_controller import ClienteController
from views.components.table_view import TableView
from views.components.alerts import Alerts
from views.components.searchable_combobox import SearchableComboBox
from views.components.cliente_modal import ClienteFormModal


class PrestamosFrame(ctk.CTkFrame):
    """Gestión de Préstamos y Devoluciones de Ejemplares Físicos."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.prestamo_ctrl = PrestamoController()
        self.catalogo_ctrl = CatalogoController()
        self.cliente_ctrl = ClienteController()

        self._build_ui()
        self.refresh_prestamos()

    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Cabecera y Botones de Acción
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        header.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(
            header,
            text="Control de Préstamos y Devoluciones de Biblioteca",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_title.grid(row=0, column=0, sticky="w")

        btn_box = ctk.CTkFrame(header, fg_color="transparent")
        btn_box.grid(row=0, column=1, sticky="e")

        self.btn_nuevo_prestamo = ctk.CTkButton(
            btn_box,
            text="+ Registrar Préstamo",
            command=self._open_nuevo_prestamo_modal,
            fg_color="#10B981",
            hover_color="#059669",
            width=160,
        )
        self.btn_nuevo_prestamo.grid(row=0, column=0, padx=4)

        self.btn_devolver = ctk.CTkButton(
            btn_box,
            text="↩ Registrar Devolución",
            command=self._open_devolver_modal,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            width=170,
        )
        self.btn_devolver.grid(row=0, column=1, padx=4)

        # 2. Barra de Búsqueda
        filter_bar = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=8)
        filter_bar.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))
        filter_bar.grid_columnconfigure(1, weight=1)

        lbl_search = ctk.CTkLabel(filter_bar, text="Buscar:", font=ctk.CTkFont(weight="bold"))
        lbl_search.grid(row=0, column=0, padx=(12, 4), pady=10)

        self.entry_search = ctk.CTkEntry(
            filter_bar,
            placeholder_text="DNI Lector, Nombre, Código Ejemplar, Título de Libro...",
            height=32,
        )
        self.entry_search.grid(row=0, column=1, sticky="ew", padx=4, pady=10)
        self.entry_search.bind("<Return>", lambda e: self.refresh_prestamos())

        btn_buscar = ctk.CTkButton(
            filter_bar,
            text="Buscar",
            width=90,
            command=self.refresh_prestamos,
            fg_color="#1F4E79",
            hover_color="#153655",
        )
        btn_buscar.grid(row=0, column=2, padx=4, pady=10)

        btn_limpiar = ctk.CTkButton(
            filter_bar,
            text="Limpiar",
            width=80,
            command=self._clear_filters,
            fg_color="#374151",
            hover_color="#1F2937",
        )
        btn_limpiar.grid(row=0, column=3, padx=(4, 12), pady=10)

        # 3. Pestañas: Préstamos Activos (VW_PrestamosActivos) e Historial Completo
        self.tabview = ctk.CTkTabview(self, fg_color="#181B20")
        self.tabview.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))

        tab_activos = self.tabview.add("Préstamos Activos (En Curso / Atrasados)")
        tab_activos.grid_rowconfigure(0, weight=1)
        tab_activos.grid_columnconfigure(0, weight=1)

        self.table_activos = TableView(
            tab_activos,
            fg_color="transparent",
            on_double_click=lambda row: self._open_devolver_modal_with_row(row),
        )
        self.table_activos.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        tab_historial = self.tabview.add("Historial Completo de Préstamos")
        tab_historial.grid_rowconfigure(0, weight=1)
        tab_historial.grid_columnconfigure(0, weight=1)

        self.table_historial = TableView(tab_historial, fg_color="transparent")
        self.table_historial.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

    def _clear_filters(self):
        self.entry_search.delete(0, "end")
        self.refresh_prestamos()

    def refresh_prestamos(self):
        search = self.entry_search.get().strip() or None
        df_activos = self.prestamo_ctrl.get_prestamos_activos_df(search)
        self.table_activos.load_dataframe(df_activos, hide_columns=["IdPrestamo"])

        df_hist = self.prestamo_ctrl.get_historial_df(search)
        self.table_historial.load_dataframe(df_hist, hide_columns=["IdPrestamo"])

    # -------------------------------------------------------------------------
    # MODAL: Registrar Préstamo (con validación de Trigger de SQL Server)
    # -------------------------------------------------------------------------
    def _open_nuevo_prestamo_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Registrar Salida de Préstamo")
        modal.geometry("540x620")
        modal.minsize(500, 560)
        modal.grab_set()

        lbl_modal = ctk.CTkLabel(
            modal, text="Registro de Préstamo a Lector", font=ctk.CTkFont(size=16, weight="bold")
        )
        lbl_modal.pack(pady=(16, 10))

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=6)

        # Cabecera de Lector con botón para registrar nuevo lector si no está registrado
        cli_header = ctk.CTkFrame(frame, fg_color="transparent")
        cli_header.pack(fill="x", pady=(4, 2))
        cli_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cli_header,
            text="Seleccione Lector (Cliente) *:",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        def _on_nuevo_cliente_creado(nuevo_dni: str = ""):
            nonlocal clientes
            clientes = self.cliente_ctrl.get_clientes_lookup()
            cli_displays = [c["display"] for c in clientes]
            cb_cli.configure(values=cli_displays)

            if nuevo_dni:
                match = next((c["display"] for c in clientes if nuevo_dni in c["display"]), None)
                if match:
                    cb_cli.set(match)
                elif cli_displays:
                    cb_cli.set(cli_displays[-1])
            elif cli_displays:
                cb_cli.set(cli_displays[-1])

        def _abrir_modal_agregar_cliente():
            ClienteFormModal(
                modal,
                cliente_ctrl=self.cliente_ctrl,
                is_edit=False,
                on_success=_on_nuevo_cliente_creado,
            )

        btn_add_cliente = ctk.CTkButton(
            cli_header,
            text="+ Agregar Nuevo Lector",
            width=150,
            height=26,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#10B981",
            hover_color="#059669",
            command=_abrir_modal_agregar_cliente,
        )
        btn_add_cliente.grid(row=0, column=1, sticky="e")

        clientes = self.cliente_ctrl.get_clientes_lookup()
        cli_displays = [c["display"] for c in clientes]
        cb_cli = SearchableComboBox(frame, values=cli_displays, placeholder_text="Escriba DNI o nombre del lector...", width=480)
        cb_cli.pack(fill="x", pady=(0, 2))
        if cli_displays:
            cb_cli.set(cli_displays[0])

        lbl_hint_cli = ctk.CTkLabel(
            frame,
            text="💡 ¿No encuentras al lector? Haz clic en '+ Agregar Nuevo Lector' para registrarlo al instante.",
            font=ctk.CTkFont(size=11),
            text_color="#9CA3AF",
            anchor="w",
        )
        lbl_hint_cli.pack(fill="x", pady=(0, 8))

        # Ejemplar Físico con búsqueda
        ctk.CTkLabel(frame, text="Seleccione Ejemplar Físico Disponible *:", anchor="w").pack(fill="x", pady=(4, 2))
        ejemplares = self.catalogo_ctrl.get_ejemplares_disponibles()
        ej_displays = [e["display"] for e in ejemplares]
        cb_ej = SearchableComboBox(frame, values=ej_displays, placeholder_text="Escriba código EJ-XXXX o título...", width=480)
        cb_ej.pack(fill="x", pady=(0, 8))
        if ej_displays:
            cb_ej.set(ej_displays[0])

        # Plazo en días
        ctk.CTkLabel(frame, text="Plazo del Préstamo (Días) *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_dias = ctk.CTkEntry(frame, placeholder_text="ej. 7, 14...")
        entry_dias.insert(0, "7")
        entry_dias.pack(fill="x", pady=(0, 8))

        # Observaciones
        ctk.CTkLabel(frame, text="Observaciones / Motivo de Préstamo:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_obs = ctk.CTkTextbox(frame, height=65)
        entry_obs.pack(fill="x", pady=(0, 14))

        def _guardar_prestamo():
            cli_sel = cb_cli.get()
            id_cliente = None
            for c in clientes:
                if c["display"] == cli_sel:
                    id_cliente = c["id_cliente"]
                    break

            ej_sel = cb_ej.get()
            id_ejemplar = None
            for e in ejemplares:
                if e["display"] == ej_sel:
                    id_ejemplar = e["id_ejemplar"]
                    break

            try:
                dias = int(entry_dias.get().strip())
            except ValueError:
                Alerts.show_error("Validación", "Los días de préstamo deben ser un número entero válido.", modal)
                return

            if not id_cliente or not id_ejemplar:
                Alerts.show_error("Validación", "Debe seleccionar un lector y un ejemplar.", modal)
                return

            obs = entry_obs.get("1.0", "end-1c").strip()

            # Llamada al controlador que invoca el INSERT gobernado por TR_ValidarYPrestarEjemplar
            ok, msg = self.prestamo_ctrl.registrar_prestamo(
                id_cliente=id_cliente,
                id_ejemplar=id_ejemplar,
                dias_prestamo=dias,
                observaciones=obs,
            )
            if ok:
                Alerts.show_info("Préstamo Exitoso", msg, modal)
                modal.destroy()
                self.refresh_prestamos()
            else:
                # Muestra el mensaje del RAISERROR devuelto por SQL Server
                Alerts.show_error("Regla de Negocio (SQL Server)", msg, modal)

        btn_guardar = ctk.CTkButton(
            modal, text="Confirmar y Prestar Ejemplar", command=_guardar_prestamo, fg_color="#10B981", height=38
        )
        btn_guardar.pack(fill="x", padx=24, pady=(0, 16))

    # -------------------------------------------------------------------------
    # MODAL: Registrar Devolución (Triggers TR_DevolverEjemplar)
    # -------------------------------------------------------------------------
    def _open_devolver_modal(self):
        selected = self.table_activos.get_selected_row()
        if not selected:
            Alerts.show_warning(
                "Selección Requerida",
                "Por favor, seleccione un préstamo activo de la tabla para registrar su devolución.",
                self,
            )
            return
        self._open_devolver_modal_with_row(selected)

    def _open_devolver_modal_with_row(self, row_data: dict):
        id_prestamo = int(row_data.get("IdPrestamo", 0))
        cliente = row_data.get("Cliente", "")
        ejemplar = row_data.get("CodigoEjemplar", "")
        libro = row_data.get("Titulo", "")

        modal = ctk.CTkToplevel(self)
        modal.title("Registrar Devolución de Ejemplar")
        modal.geometry("480x420")
        modal.minsize(450, 380)
        modal.grab_set()

        lbl_modal = ctk.CTkLabel(
            modal, text="Devolución y Liberación de Ejemplar", font=ctk.CTkFont(size=16, weight="bold")
        )
        lbl_modal.pack(pady=(16, 10))

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=6)

        info_text = (
            f"ID Préstamo: {id_prestamo}\n"
            f"Lector: {cliente}\n"
            f"Ejemplar Físico: {ejemplar}\n"
            f"Libro: {libro}"
        )
        lbl_info = ctk.CTkLabel(
            frame,
            text=info_text,
            font=ctk.CTkFont(size=12),
            justify="left",
            anchor="w",
            fg_color="#181B20",
            corner_radius=6,
            padx=12,
            pady=8,
        )
        lbl_info.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(frame, text="Observaciones de Devolución (Estado del ejemplar recibido):", anchor="w").pack(
            fill="x", pady=(4, 2)
        )
        entry_obs = ctk.CTkTextbox(frame, height=70)
        entry_obs.insert("1.0", "Devuelto en buen estado")
        entry_obs.pack(fill="x", pady=(0, 14))

        def _confirmar_devolucion():
            obs = entry_obs.get("1.0", "end-1c").strip()
            ok, msg = self.prestamo_ctrl.devolver_prestamo(id_prestamo, obs)
            if ok:
                Alerts.show_info("Devolución Completada", msg, modal)
                modal.destroy()
                self.refresh_prestamos()
            else:
                Alerts.show_error("Error", msg, modal)

        btn_confirm = ctk.CTkButton(
            modal,
            text="Confirmar Devolución (Liberar Ejemplar)",
            command=_confirmar_devolucion,
            fg_color="#2563EB",
            height=38,
        )
        btn_confirm.pack(fill="x", padx=24, pady=(0, 16))
