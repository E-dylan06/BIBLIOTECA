import customtkinter as ctk
from typing import Optional, Callable, Dict, Any
from controllers.cliente_controller import ClienteController
from views.components.alerts import Alerts
from views.components.searchable_combobox import SearchableComboBox


class ClienteFormModal(ctk.CTkToplevel):
    """
    Modal reutilizable para registrar o editar un lector (cliente).
    Puede invocarse tanto desde el módulo de Gestión de Lectores
    como directamente desde el módulo de Préstamos cuando un lector no esté registrado.
    """

    def __init__(
        self,
        parent,
        cliente_ctrl: ClienteController,
        is_edit: bool = False,
        data: Optional[Dict[str, Any]] = None,
        on_success: Optional[Callable[[str], None]] = None,
        **kwargs,
    ):
        super().__init__(parent, **kwargs)
        self.cliente_ctrl = cliente_ctrl
        self.is_edit = is_edit
        self.data = data or {}
        self.on_success = on_success

        self.title("Editar Lector" if is_edit else "Registrar Nuevo Lector")
        self.geometry("480x560")
        self.minsize(450, 520)
        self.grab_set()

        self._build_ui()

    def _build_ui(self):
        lbl_modal = ctk.CTkLabel(
            self,
            text="Modificación de Lector" if self.is_edit else "Nuevo Registro de Lector",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        lbl_modal.pack(pady=(16, 12))

        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=6)

        # DNI
        ctk.CTkLabel(frame, text="DNI (8 dígitos) *:", anchor="w").pack(fill="x", pady=(4, 2))
        self.entry_dni = ctk.CTkEntry(frame, placeholder_text="ej. 71234567")
        if self.is_edit and self.data:
            self.entry_dni.insert(0, str(self.data.get("DNI", "")))
            self.entry_dni.configure(state="disabled")
        self.entry_dni.pack(fill="x", pady=(0, 6))

        # Nombres
        ctk.CTkLabel(frame, text="Nombres *:", anchor="w").pack(fill="x", pady=(4, 2))
        self.entry_nombres = ctk.CTkEntry(frame, placeholder_text="ej. Juan Carlos")
        self.entry_nombres.pack(fill="x", pady=(0, 6))

        # Apellidos
        ctk.CTkLabel(frame, text="Apellidos *:", anchor="w").pack(fill="x", pady=(4, 2))
        self.entry_apellidos = ctk.CTkEntry(frame, placeholder_text="ej. Pérez Gómez")
        self.entry_apellidos.pack(fill="x", pady=(0, 6))

        if self.is_edit and self.data:
            nombre_completo = str(self.data.get("NombreCompleto", "")).split(" ", 1)
            self.entry_nombres.insert(0, nombre_completo[0] if len(nombre_completo) > 0 else "")
            self.entry_apellidos.insert(0, nombre_completo[1] if len(nombre_completo) > 1 else "")

        # Teléfono
        ctk.CTkLabel(frame, text="Teléfono:", anchor="w").pack(fill="x", pady=(4, 2))
        self.entry_tel = ctk.CTkEntry(frame, placeholder_text="ej. 987654321")
        if self.is_edit and self.data and self.data.get("Telefono"):
            self.entry_tel.insert(0, str(self.data.get("Telefono")))
        self.entry_tel.pack(fill="x", pady=(0, 6))

        # Correo
        ctk.CTkLabel(frame, text="Correo Electrónico:", anchor="w").pack(fill="x", pady=(4, 2))
        self.entry_correo = ctk.CTkEntry(frame, placeholder_text="ej. juan@email.com")
        if self.is_edit and self.data and self.data.get("Correo"):
            self.entry_correo.insert(0, str(self.data.get("Correo")))
        self.entry_correo.pack(fill="x", pady=(0, 6))

        # Estado con búsqueda
        ctk.CTkLabel(frame, text="Estado del Lector *:", anchor="w").pack(fill="x", pady=(4, 2))
        self.estados = self.cliente_ctrl.get_estados_clientes()
        est_names = [e.nombre_estado for e in self.estados]
        self.cb_est = SearchableComboBox(frame, values=est_names, placeholder_text="Seleccione estado...")
        self.cb_est.pack(fill="x", pady=(0, 14))
        if self.is_edit and self.data and self.data.get("Estado"):
            self.cb_est.set(str(self.data.get("Estado")))
        elif "Habilitado" in est_names:
            self.cb_est.set("Habilitado")

        btn_action = ctk.CTkButton(
            self,
            text="Guardar Cambios" if self.is_edit else "Registrar Lector",
            command=self._guardar,
            fg_color="#10B981" if not self.is_edit else "#1F4E79",
            height=38,
        )
        btn_action.pack(fill="x", padx=24, pady=(0, 16))

    def _guardar(self):
        dni_val = self.entry_dni.get().strip() if not self.is_edit else str(self.data.get("DNI", ""))
        nombres_val = self.entry_nombres.get().strip()
        apellidos_val = self.entry_apellidos.get().strip()
        tel_val = self.entry_tel.get().strip()
        correo_val = self.entry_correo.get().strip()

        est_sel = self.cb_est.get()
        id_estado = next((e.id_estado for e in self.estados if e.nombre_estado == est_sel), 10)

        if self.is_edit:
            id_cliente = int(self.data.get("IdCliente", 0))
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
            Alerts.show_info("Éxito", msg, self)
            dni_registrado = dni_val
            self.destroy()
            if self.on_success:
                self.on_success(dni_registrado)
        else:
            Alerts.show_error("Validación", msg, self)

    def destroy(self):
        parent = self.master
        super().destroy()
        if parent and isinstance(parent, (ctk.CTkToplevel, ctk.CTk)):
            try:
                parent.grab_set()
                parent.focus_set()
            except Exception:
                pass
