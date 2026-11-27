import customtkinter as ctk
from controllers.cliente_controller import ClienteController
from views.components.table_view import TableView
from views.components.alerts import Alerts
from views.components.searchable_combobox import SearchableComboBox


class ClientesFrame(ctk.CTkFrame):
    """Gestión de Lectores externos (Clientes), datos de contacto y estados (Habilitado/Suspendido)."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.cliente_ctrl = ClienteController()

        self._build_ui()
        self.refresh_clientes()

    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Cabecera y Botones de Acción
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        header.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(
            header,
            text="Administración de Lectores (Clientes)",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_title.grid(row=0, column=0, sticky="w")

        btn_box = ctk.CTkFrame(header, fg_color="transparent")
        btn_box.grid(row=0, column=1, sticky="e")

        self.btn_nuevo = ctk.CTkButton(
            btn_box,
            text="+ Registrar Lector",
            command=self._open_nuevo_cliente_modal,
            fg_color="#10B981",
            hover_color="#059669",
            width=150,
        )
        self.btn_nuevo.grid(row=0, column=0, padx=4)

        self.btn_editar = ctk.CTkButton(
            btn_box,
            text="✎ Editar Datos",
            command=self._open_editar_cliente_modal,
            fg_color="#1F4E79",
            hover_color="#153655",
            width=130,
        )
        self.btn_editar.grid(row=0, column=1, padx=4)

        self.btn_toggle_estado = ctk.CTkButton(
            btn_box,
            text="⚡ Habilitar / Suspender",
            command=self._toggle_estado_cliente,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            width=170,
        )
        self.btn_toggle_estado.grid(row=0, column=2, padx=4)

        # 2. Barra de Búsqueda
        filter_bar = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=8)
        filter_bar.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))
        filter_bar.grid_columnconfigure(1, weight=1)

        lbl_search = ctk.CTkLabel(filter_bar, text="Buscar:", font=ctk.CTkFont(weight="bold"))
        lbl_search.grid(row=0, column=0, padx=(12, 4), pady=10)

        self.entry_search = ctk.CTkEntry(
            filter_bar,
            placeholder_text="DNI, Nombres, Apellidos o Correo electrónico...",
            height=32,
        )
        self.entry_search.grid(row=0, column=1, sticky="ew", padx=4, pady=10)
        self.entry_search.bind("<Return>", lambda e: self.refresh_clientes())

        btn_buscar = ctk.CTkButton(
            filter_bar,
            text="Buscar",
            width=90,
            command=self.refresh_clientes,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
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

        # 3. Tabla de Lectores
        table_container = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=10)
        table_container.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        self.table = TableView(
            table_container,
            fg_color="transparent",
            on_double_click=lambda r: self._open_editar_cliente_modal(),
        )
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    def _clear_filters(self):
        self.entry_search.delete(0, "end")
        self.refresh_clientes()

    def refresh_clientes(self):
        search = self.entry_search.get().strip() or None
        df = self.cliente_ctrl.get_clientes_df(search)
        self.table.load_dataframe(df, hide_columns=["IdCliente"])

    def _toggle_estado_cliente(self):
        selected = self.table.get_selected_row()
        if not selected:
            Alerts.show_warning("Selección", "Por favor seleccione un lector de la tabla.", self)
            return

        id_cliente = int(selected.get("IdCliente", 0))
        nombre = selected.get("NombreCompleto", "")
        estado_actual = str(selected.get("Estado", "")).strip()

        estados = self.cliente_ctrl.get_estados_clientes()
        id_hab = next((e.id_estado for e in estados if e.nombre_estado == "Habilitado"), 10)
        id_susp = next((e.id_estado for e in estados if e.nombre_estado == "Suspendido"), 11)

        nuevo_id = id_susp if estado_actual == "Habilitado" else id_hab
        nuevo_nombre = "SUSPENDIDO" if estado_actual == "Habilitado" else "HABILITADO"

        if not Alerts.confirm(
            "Confirmar Cambio de Estado",
            f"¿Desea cambiar el estado del lector '{nombre}' a {nuevo_nombre}?",
            self,
        ):
            return

        ok, msg = self.cliente_ctrl.cambiar_estado(id_cliente, nuevo_id)
        if ok:
            Alerts.show_info("Estado Actualizado", msg, self)
            self.refresh_clientes()
        else:
            Alerts.show_error("Error", msg, self)

    # -------------------------------------------------------------------------
    # MODAL: Registrar / Editar Lector
    # -------------------------------------------------------------------------
    def _open_nuevo_cliente_modal(self):
        self._open_cliente_form_modal(is_edit=False)

    def _open_editar_cliente_modal(self):
        selected = self.table.get_selected_row()
        if not selected:
            Alerts.show_warning("Selección", "Por favor seleccione un lector para editar.", self)
            return
        self._open_cliente_form_modal(is_edit=True, data=selected)

    def _open_cliente_form_modal(self, is_edit: bool, data: dict = None):
        modal = ctk.CTkToplevel(self)
        modal.title("Editar Lector" if is_edit else "Registrar Nuevo Lector")
        modal.geometry("480x560")
        modal.minsize(450, 520)
        modal.grab_set()

        lbl_modal = ctk.CTkLabel(
            modal,
            text="Modificación de Lector" if is_edit else "Nuevo Registro de Lector",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        lbl_modal.pack(pady=(16, 12))

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=6)

        # DNI
        ctk.CTkLabel(frame, text="DNI (8 dígitos) *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_dni = ctk.CTkEntry(frame, placeholder_text="ej. 71234567")
        if is_edit and data:
            entry_dni.insert(0, str(data.get("DNI", "")))
            entry_dni.configure(state="disabled")
        entry_dni.pack(fill="x", pady=(0, 6))

        # Nombres
        ctk.CTkLabel(frame, text="Nombres *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_nombres = ctk.CTkEntry(frame, placeholder_text="ej. Juan Carlos")
        entry_nombres.pack(fill="x", pady=(0, 6))

        # Apellidos
        ctk.CTkLabel(frame, text="Apellidos *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_apellidos = ctk.CTkEntry(frame, placeholder_text="ej. Pérez Gómez")
        entry_apellidos.pack(fill="x", pady=(0, 6))

        if is_edit and data:
            nombre_completo = str(data.get("NombreCompleto", "")).split(" ", 1)
            entry_nombres.insert(0, nombre_completo[0] if len(nombre_completo) > 0 else "")
            entry_apellidos.insert(0, nombre_completo[1] if len(nombre_completo) > 1 else "")

        # Teléfono
        ctk.CTkLabel(frame, text="Teléfono:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_tel = ctk.CTkEntry(frame, placeholder_text="ej. 987654321")
        if is_edit and data and data.get("Telefono"):
            entry_tel.insert(0, str(data.get("Telefono")))
        entry_tel.pack(fill="x", pady=(0, 6))

        # Correo
        ctk.CTkLabel(frame, text="Correo Electrónico:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_correo = ctk.CTkEntry(frame, placeholder_text="ej. juan@email.com")
        if is_edit and data and data.get("Correo"):
            entry_correo.insert(0, str(data.get("Correo")))
        entry_correo.pack(fill="x", pady=(0, 6))

        # Estado con búsqueda
        ctk.CTkLabel(frame, text="Estado del Lector *:", anchor="w").pack(fill="x", pady=(4, 2))
        estados = self.cliente_ctrl.get_estados_clientes()
        est_names = [e.nombre_estado for e in estados]
        cb_est = SearchableComboBox(frame, values=est_names, placeholder_text="Seleccione estado...")
        cb_est.pack(fill="x", pady=(0, 14))
        if is_edit and data and data.get("Estado"):
            cb_est.set(str(data.get("Estado")))
        elif "Habilitado" in est_names:
            cb_est.set("Habilitado")

        def _guardar():
            dni_val = entry_dni.get().strip() if not is_edit else str(data.get("DNI", ""))
            nombres_val = entry_nombres.get().strip()
            apellidos_val = entry_apellidos.get().strip()
            tel_val = entry_tel.get().strip()
            correo_val = entry_correo.get().strip()

            est_sel = cb_est.get()
            id_estado = next((e.id_estado for e in estados if e.nombre_estado == est_sel), 10)

            if is_edit:
                id_cliente = int(data.get("IdCliente", 0))
                ok, msg = self.cliente_ctrl.actualizar_cliente(
                    id_cliente=id_cliente,
                    dni=dni_val,
                    nombres=nombres_val,
                    apellidos=apellidos_val,
                    telefono=tel_val,
                    correo=correo_val,
                    id_estado=id_estado,
                )
            else:
                ok, msg = self.cliente_ctrl.registrar_cliente(
                    dni=dni_val,
                    nombres=nombres_val,
                    apellidos=apellidos_val,
                    telefono=tel_val,
                    correo=correo_val,
                    id_estado=id_estado,
                )

            if ok:
                Alerts.show_info("Éxito", msg, modal)
                modal.destroy()
                self.refresh_clientes()
            else:
                Alerts.show_error("Validación", msg, modal)

        btn_action = ctk.CTkButton(
            modal,
            text="Guardar Cambios" if is_edit else "Registrar Lector",
            command=_guardar,
            fg_color="#10B981" if not is_edit else "#1F4E79",
            height=38,
        )
        btn_action.pack(fill="x", padx=24, pady=(0, 16))
