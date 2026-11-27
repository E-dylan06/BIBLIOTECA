import math
import customtkinter as ctk
from tkinter import ttk
from typing import Optional
from controllers.catalogo_controller import CatalogoController
from views.components.table_view import TableView
from views.components.alerts import Alerts


class CatalogoFrame(ctk.CTkFrame):
    """Gestión de Catálogo Multinivel (Obras conceptuales, Ediciones y Ejemplares físicos)."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.catalogo_ctrl = CatalogoController()
        self._current_page = 1
        self._page_size = 10
        self._df_stock_total = None

        self._build_ui()
        self.refresh_catalogo()

    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Cabecera y Barra de Filtros
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        header.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(
            header,
            text="Catálogo Bibliográfico y Control de Ejemplares Físicos",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#FFFFFF",
        )
        lbl_title.grid(row=0, column=0, sticky="w")

        # Botones de Acción Superior
        btn_box = ctk.CTkFrame(header, fg_color="transparent")
        btn_box.grid(row=0, column=1, sticky="e")

        self.btn_nuevo_libro = ctk.CTkButton(
            btn_box,
            text="+ Nueva Obra / Edición",
            command=self._open_nuevo_libro_modal,
            fg_color="#10B981",
            hover_color="#059669",
            width=170,
        )
        self.btn_nuevo_libro.grid(row=0, column=0, padx=4)

        self.btn_nuevo_ejemplar = ctk.CTkButton(
            btn_box,
            text="+ Nuevo Ejemplar Físico",
            command=self._open_nuevo_ejemplar_modal,
            fg_color="#1F4E79",
            hover_color="#153655",
            width=170,
        )
        self.btn_nuevo_ejemplar.grid(row=0, column=1, padx=4)

        self.btn_cambiar_estado = ctk.CTkButton(
            btn_box,
            text="⚙ Cambiar Estado Físico",
            command=self._open_cambiar_estado_modal,
            fg_color="#4B5563",
            hover_color="#374151",
            width=160,
        )
        self.btn_cambiar_estado.grid(row=0, column=2, padx=4)

        # 2. Barra de Búsqueda y Filtro de Categoría
        filter_bar = ctk.CTkFrame(self, fg_color="#181B20", corner_radius=8)
        filter_bar.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))
        filter_bar.grid_columnconfigure(1, weight=1)

        lbl_search = ctk.CTkLabel(filter_bar, text="Buscar:", font=ctk.CTkFont(weight="bold"))
        lbl_search.grid(row=0, column=0, padx=(12, 4), pady=10)

        self.entry_search = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Título, ISBN, Autor, Editorial...",
            height=32,
        )
        self.entry_search.grid(row=0, column=1, sticky="ew", padx=4, pady=10)
        self.entry_search.bind("<Return>", lambda e: self.refresh_catalogo())

        # Selector de Categorías
        lbl_cat = ctk.CTkLabel(filter_bar, text="Categoría:", font=ctk.CTkFont(weight="bold"))
        lbl_cat.grid(row=0, column=2, padx=(12, 4), pady=10)

        self.cb_categoria = ctk.CTkComboBox(
            filter_bar,
            values=["Todas las Categorías"],
            command=lambda v: self.refresh_catalogo(),
            width=200,
            state="readonly",
        )
        self.cb_categoria.grid(row=0, column=3, padx=4, pady=10)

        btn_buscar = ctk.CTkButton(
            filter_bar,
            text="Buscar",
            width=90,
            command=self.refresh_catalogo,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
        )
        btn_buscar.grid(row=0, column=4, padx=4, pady=10)

        btn_limpiar = ctk.CTkButton(
            filter_bar,
            text="Limpiar",
            width=80,
            command=self._clear_filters,
            fg_color="#374151",
            hover_color="#1F2937",
        )
        btn_limpiar.grid(row=0, column=5, padx=(4, 12), pady=10)

        # 3. Vista con Tabs: Catálogo (Vista Stock) y Ejemplares Individuales
        self.tabview = ctk.CTkTabview(self, fg_color="#181B20")
        self.tabview.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))

        tab_stock = self.tabview.add("Catálogo Consolidado (Stock)")
        tab_stock.grid_rowconfigure(0, weight=1)
        tab_stock.grid_columnconfigure(0, weight=1)

        self.table_stock = TableView(tab_stock, fg_color="transparent")
        self.table_stock.grid(row=0, column=0, sticky="nsew", padx=4, pady=(4, 0))

        # Barra de Paginación para Catálogo y Stock
        pag_frame = ctk.CTkFrame(tab_stock, fg_color="#14171C", corner_radius=6, height=42)
        pag_frame.grid(row=1, column=0, sticky="ew", padx=4, pady=(4, 4))
        pag_frame.grid_columnconfigure(0, weight=1)

        # Información izquierda: "Mostrando X-Y de Z libros"
        self.lbl_page_info = ctk.CTkLabel(
            pag_frame,
            text="Mostrando 0 de 0 registros",
            font=ctk.CTkFont(size=11),
            text_color="#9CA3AF",
        )
        self.lbl_page_info.grid(row=0, column=0, sticky="w", padx=12, pady=6)

        # Controles derecha: selector de tamaño de página y botones
        controls_right = ctk.CTkFrame(pag_frame, fg_color="transparent")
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
        self.cb_page_size.set("10")
        self.cb_page_size.pack(side="left", padx=(0, 12))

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

        tab_ejemplares = self.tabview.add("Inventario Individual de Ejemplares")
        tab_ejemplares.grid_rowconfigure(0, weight=1)
        tab_ejemplares.grid_columnconfigure(0, weight=1)

        self.table_ejemplares = TableView(tab_ejemplares, fg_color="transparent")
        self.table_ejemplares.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        self._load_categorias_filter()

    def _load_categorias_filter(self):
        categorias = self.catalogo_ctrl.get_categorias()
        vals = ["Todas las Categorías"] + [c.nombre_categoria for c in categorias]
        self.cb_categoria.configure(values=vals)
        self.cb_categoria.set("Todas las Categorías")

    def _clear_filters(self):
        self.entry_search.delete(0, "end")
        self.cb_categoria.set("Todas las Categorías")
        self.refresh_catalogo()

    def refresh_catalogo(self, reset_page: bool = True):
        if reset_page:
            self._current_page = 1

        search = self.entry_search.get().strip() or None
        cat_nombre = self.cb_categoria.get()
        id_categoria = None
        if cat_nombre and cat_nombre != "Todas las Categorías":
            for c in self.catalogo_ctrl.get_categorias():
                if c.nombre_categoria == cat_nombre:
                    id_categoria = c.id_categoria
                    break

        self._df_stock_total = self.catalogo_ctrl.get_catalogo_stock(search, id_categoria)
        self._render_stock_page()

        df_ej = self.catalogo_ctrl.get_ejemplares_df(search=search)
        self.table_ejemplares.load_dataframe(df_ej)

    def _render_stock_page(self):
        if self._df_stock_total is None or self._df_stock_total.empty:
            self.table_stock.clear()
            self.lbl_page_info.configure(text="Mostrando 0 de 0 registros")
            self.lbl_page_number.configure(text="Pág. 0 de 0")
            self.btn_first.configure(state="disabled")
            self.btn_prev.configure(state="disabled")
            self.btn_next.configure(state="disabled")
            self.btn_last.configure(state="disabled")
            return

        total_rows = len(self._df_stock_total)
        total_pages = max(1, math.ceil(total_rows / self._page_size))

        if self._current_page > total_pages:
            self._current_page = total_pages
        elif self._current_page < 1:
            self._current_page = 1

        start_idx = (self._current_page - 1) * self._page_size
        end_idx = min(start_idx + self._page_size, total_rows)

        # Slice de filas de la página actual
        df_page = self._df_stock_total.iloc[start_idx:end_idx].copy()

        # Quitar columna IdEdicion si existe
        if "IdEdicion" in df_page.columns:
            df_page = df_page.drop(columns=["IdEdicion"])

        # Insertar contador de filas consecutivo continuo
        consecutivos = list(range(start_idx + 1, end_idx + 1))
        df_page.insert(0, "N°", consecutivos)

        self.table_stock.load_dataframe(df_page)

        # Actualizar etiquetas de paginación
        self.lbl_page_info.configure(
            text=f"Mostrando {start_idx + 1} - {end_idx} de {total_rows} registros"
        )
        self.lbl_page_number.configure(text=f"Pág. {self._current_page} de {total_pages}")

        # Habilitar o deshabilitar botones
        self.btn_first.configure(state="normal" if self._current_page > 1 else "disabled")
        self.btn_prev.configure(state="normal" if self._current_page > 1 else "disabled")
        self.btn_next.configure(state="normal" if self._current_page < total_pages else "disabled")
        self.btn_last.configure(state="normal" if self._current_page < total_pages else "disabled")

    def _change_page(self, delta: int):
        self._current_page += delta
        self._render_stock_page()

    def _go_to_page(self, page: int):
        self._current_page = page
        self._render_stock_page()

    def _go_to_last_page(self):
        if self._df_stock_total is not None and not self._df_stock_total.empty:
            total_pages = max(1, math.ceil(len(self._df_stock_total) / self._page_size))
            self._current_page = total_pages
            self._render_stock_page()

    def _on_page_size_changed(self, new_size_str: str):
        try:
            self._page_size = int(new_size_str)
            self._current_page = 1
            self._render_stock_page()
        except ValueError:
            pass

    # -------------------------------------------------------------------------
    # MODAL: Nuevo Libro con Edición y Autores
    # -------------------------------------------------------------------------
    def _open_nuevo_libro_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Registrar Nueva Obra y Edición Comercial")
        modal.geometry("580x680")
        modal.minsize(500, 600)
        modal.grab_set()

        modal.grid_columnconfigure(0, weight=1)

        lbl_modal_title = ctk.CTkLabel(
            modal,
            text="Datos de la Obra y Edición",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        lbl_modal_title.pack(pady=(16, 12))

        scroll = ctk.CTkScrollableFrame(modal, width=520, height=520)
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Título
        ctk.CTkLabel(scroll, text="Título de la Obra *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_titulo = ctk.CTkEntry(scroll, placeholder_text="ej. Algoritmos y Estructuras de Datos")
        entry_titulo.pack(fill="x", pady=(0, 6))

        # Categoría
        ctk.CTkLabel(scroll, text="Categoría *:", anchor="w").pack(fill="x", pady=(4, 2))
        cats = self.catalogo_ctrl.get_categorias()
        cat_names = [c.nombre_categoria for c in cats]
        cb_cat = ctk.CTkComboBox(scroll, values=cat_names, state="readonly")
        cb_cat.pack(fill="x", pady=(0, 6))
        if cat_names:
            cb_cat.set(cat_names[0])

        # Editorial
        ctk.CTkLabel(scroll, text="Editorial *:", anchor="w").pack(fill="x", pady=(4, 2))
        edits = self.catalogo_ctrl.get_editoriales()
        edit_names = [e.nombre_editorial for e in edits]
        cb_edit = ctk.CTkComboBox(scroll, values=edit_names, state="readonly")
        cb_edit.pack(fill="x", pady=(0, 6))
        if edit_names:
            cb_edit.set(edit_names[0])

        # Idioma
        ctk.CTkLabel(scroll, text="Idioma *:", anchor="w").pack(fill="x", pady=(4, 2))
        idiomas = self.catalogo_ctrl.get_idiomas()
        idioma_names = [i.nombre_idioma for i in idiomas]
        cb_idioma = ctk.CTkComboBox(scroll, values=idioma_names, state="readonly")
        cb_idioma.pack(fill="x", pady=(0, 6))
        if idioma_names:
            cb_idioma.set(idioma_names[0])

        # Autor Principal
        ctk.CTkLabel(scroll, text="Autor Principal *:", anchor="w").pack(fill="x", pady=(4, 2))
        autores = self.catalogo_ctrl.get_autores()
        autor_names = [a.nombre_completo for a in autores]
        cb_autor = ctk.CTkComboBox(scroll, values=autor_names, state="readonly")
        cb_autor.pack(fill="x", pady=(0, 6))
        if autor_names:
            cb_autor.set(autor_names[0])

        # ISBN con opción de autogenerar
        isbn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        isbn_frame.pack(fill="x", pady=(4, 2))
        ctk.CTkLabel(isbn_frame, text="ISBN *:", anchor="w").pack(side="left")

        def _generar_isbn_demo():
            import random
            nuevo_isbn = f"978-{random.randint(100, 999)}-{random.randint(1000, 9999)}-{random.randint(1, 9)}"
            entry_isbn.delete(0, "end")
            entry_isbn.insert(0, nuevo_isbn)

        btn_rnd_isbn = ctk.CTkButton(
            isbn_frame,
            text="🎲 Generar ISBN",
            width=110,
            height=22,
            font=ctk.CTkFont(size=10),
            fg_color="#374151",
            hover_color="#4B5563",
            command=_generar_isbn_demo,
        )
        btn_rnd_isbn.pack(side="right")

        entry_isbn = ctk.CTkEntry(scroll, placeholder_text="ej. 978-6070732890")
        entry_isbn.pack(fill="x", pady=(0, 6))

        # Número de Edición
        ctk.CTkLabel(scroll, text="Número / Nombre de Edición *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_num_ed = ctk.CTkEntry(scroll, placeholder_text="ej. 1ra Edición")
        entry_num_ed.insert(0, "1ra Edición")
        entry_num_ed.pack(fill="x", pady=(0, 6))

        # Año de Publicación
        ctk.CTkLabel(scroll, text="Año de Publicación *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_anio = ctk.CTkEntry(scroll, placeholder_text="ej. 2024")
        entry_anio.insert(0, "2024")
        entry_anio.pack(fill="x", pady=(0, 6))

        # Número de Páginas
        ctk.CTkLabel(scroll, text="Número de Páginas (opcional):", anchor="w").pack(fill="x", pady=(4, 2))
        entry_pags = ctk.CTkEntry(scroll, placeholder_text="ej. 450")
        entry_pags.pack(fill="x", pady=(0, 6))

        # Resumen
        ctk.CTkLabel(scroll, text="Resumen Conceptual:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_resumen = ctk.CTkTextbox(scroll, height=60)
        entry_resumen.pack(fill="x", pady=(0, 10))

        def _guardar():
            titulo = entry_titulo.get().strip()
            cat_sel = cb_cat.get()
            edit_sel = cb_edit.get()
            idioma_sel = cb_idioma.get()
            autor_sel = cb_autor.get()

            id_cat = next((c.id_categoria for c in cats if c.nombre_categoria == cat_sel), None)
            id_edit = next((e.id_editorial for e in edits if e.nombre_editorial == edit_sel), None)
            id_idioma = next((i.id_idioma for i in idiomas if i.nombre_idioma == idioma_sel), None)
            id_autor = next((a.id_autor for a in autores if a.nombre_completo == autor_sel), None)

            if not all([id_cat, id_edit, id_idioma, id_autor]):
                Alerts.show_error("Error", "Faltan datos de catálogos auxiliares.", modal)
                return

            ok, msg = self.catalogo_ctrl.registrar_libro_con_edicion(
                titulo=titulo,
                id_categoria=id_cat,
                id_editorial=id_edit,
                id_idioma=id_idioma,
                isbn=entry_isbn.get().strip(),
                numero_edicion=entry_num_ed.get().strip(),
                anio_publicacion_str=entry_anio.get().strip(),
                numero_paginas_str=entry_pags.get().strip(),
                resumen=entry_resumen.get("1.0", "end-1c").strip(),
                resena=None,
                id_autores=[id_autor],
            )
            if ok:
                Alerts.show_info("Éxito", msg, modal)
                modal.destroy()
                self.refresh_catalogo()
            else:
                Alerts.show_error("Validación", msg, modal)

        btn_guardar = ctk.CTkButton(
            modal, text="Guardar Obra y Edición", command=_guardar, fg_color="#10B981", height=38
        )
        btn_guardar.pack(fill="x", padx=20, pady=(0, 16))

    # -------------------------------------------------------------------------
    # MODAL: Nuevo Ejemplar Físico
    # -------------------------------------------------------------------------
    def _open_nuevo_ejemplar_modal(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Registrar Nuevo Ejemplar Físico (Copia)")
        modal.geometry("520x520")
        modal.minsize(480, 480)
        modal.grab_set()

        lbl_modal = ctk.CTkLabel(
            modal, text="Registro de Ejemplar Físico", font=ctk.CTkFont(size=16, weight="bold")
        )
        lbl_modal.pack(pady=(16, 12))

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=10)

        # Edición a asociar
        ctk.CTkLabel(frame, text="Seleccione Edición / Obra *:", anchor="w").pack(fill="x", pady=(4, 2))
        ediciones = self.catalogo_ctrl.get_ediciones_lookup()
        ed_displays = [e["display"] for e in ediciones]
        cb_ed = ctk.CTkComboBox(frame, values=ed_displays, state="readonly", width=460)
        cb_ed.pack(fill="x", pady=(0, 8))
        if ed_displays:
            cb_ed.set(ed_displays[0])

        # Código de Ejemplar
        ctk.CTkLabel(frame, text="Código Único de Ejemplar (ej. EJ-0010) *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_codigo = ctk.CTkEntry(frame, placeholder_text="EJ-XXXX")
        entry_codigo.pack(fill="x", pady=(0, 8))

        # Ubicación en Estante
        ctk.CTkLabel(frame, text="Ubicación Física (Estante / Pasillo) *:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_ubicacion = ctk.CTkEntry(frame, placeholder_text="ej. Estante B-2, Nivel 3")
        entry_ubicacion.pack(fill="x", pady=(0, 8))

        # Estado Inicial
        ctk.CTkLabel(frame, text="Estado Físico Inicial *:", anchor="w").pack(fill="x", pady=(4, 2))
        estados = self.catalogo_ctrl.get_estados_ejemplares()
        est_names = [e.nombre_estado for e in estados]
        cb_est = ctk.CTkComboBox(frame, values=est_names, state="readonly")
        cb_est.pack(fill="x", pady=(0, 8))
        if "Disponible" in est_names:
            cb_est.set("Disponible")

        # Observación
        ctk.CTkLabel(frame, text="Observación Física / Deterioro:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_obs = ctk.CTkEntry(frame, placeholder_text="ej. Tapa dura nueva, sin marcas")
        entry_obs.pack(fill="x", pady=(0, 16))

        def _guardar_ejemplar():
            ed_sel = cb_ed.get()
            id_edicion = None
            for e in ediciones:
                if e["display"] == ed_sel:
                    id_edicion = e["id_edicion"]
                    break

            est_sel = cb_est.get()
            id_estado = next((es.id_estado for es in estados if es.nombre_estado == est_sel), None)

            if not id_edicion or not id_estado:
                Alerts.show_error("Error", "Selección no válida.", modal)
                return

            ok, msg = self.catalogo_ctrl.registrar_ejemplar(
                id_edicion=id_edicion,
                codigo_ejemplar=entry_codigo.get().strip(),
                ubicacion_estante=entry_ubicacion.get().strip(),
                id_estado=id_estado,
                observacion=entry_obs.get().strip(),
            )
            if ok:
                Alerts.show_info("Éxito", msg, modal)
                modal.destroy()
                self.refresh_catalogo()
            else:
                Alerts.show_error("Error", msg, modal)

        btn_guardar = ctk.CTkButton(
            modal, text="Registrar Ejemplar", command=_guardar_ejemplar, fg_color="#1F4E79", height=38
        )
        btn_guardar.pack(fill="x", padx=24, pady=(0, 16))

    # -------------------------------------------------------------------------
    # MODAL: Cambiar Estado Físico de Ejemplar (Dañado, Mantenimiento, etc.)
    # -------------------------------------------------------------------------
    def _open_cambiar_estado_modal(self):
        selected = self.table_ejemplares.get_selected_row()
        if not selected:
            Alerts.show_warning(
                "Selección Requerida",
                "Por favor, seleccione un ejemplar de la pestaña 'Inventario Individual de Ejemplares'.",
                self,
            )
            return

        id_ejemplar = int(selected.get("IdEjemplar", 0))
        codigo = selected.get("CodigoEjemplar", "")
        libro = selected.get("Libro", "")

        modal = ctk.CTkToplevel(self)
        modal.title("Modificar Estado Físico del Ejemplar")
        modal.geometry("460x420")
        modal.minsize(420, 380)
        modal.grab_set()

        lbl_info = ctk.CTkLabel(
            modal,
            text=f"Ejemplar: {codigo} - {libro}",
            font=ctk.CTkFont(size=14, weight="bold"),
            wraplength=400,
        )
        lbl_info.pack(pady=(16, 12))

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=8)

        ctk.CTkLabel(frame, text="Nuevo Estado Físico *:", anchor="w").pack(fill="x", pady=(4, 2))
        estados = self.catalogo_ctrl.get_estados_ejemplares()
        est_names = [e.nombre_estado for e in estados]
        cb_est = ctk.CTkComboBox(frame, values=est_names, state="readonly")
        cb_est.pack(fill="x", pady=(0, 10))

        estado_actual = selected.get("EstadoFisico", "")
        if estado_actual in est_names:
            cb_est.set(estado_actual)

        ctk.CTkLabel(frame, text="Observación de Estado / Deterioro:", anchor="w").pack(fill="x", pady=(4, 2))
        entry_obs = ctk.CTkTextbox(frame, height=80)
        entry_obs.pack(fill="x", pady=(0, 12))
        if selected.get("Observaciones"):
            entry_obs.insert("1.0", str(selected.get("Observaciones")))

        def _actualizar():
            est_sel = cb_est.get()
            id_estado = next((es.id_estado for es in estados if es.nombre_estado == est_sel), None)
            obs = entry_obs.get("1.0", "end-1c").strip()

            ok, msg = self.catalogo_ctrl.actualizar_estado_ejemplar(id_ejemplar, id_estado, obs)
            if ok:
                Alerts.show_info("Éxito", msg, modal)
                modal.destroy()
                self.refresh_catalogo()
            else:
                Alerts.show_error("Error", msg, modal)

        btn_update = ctk.CTkButton(
            modal, text="Guardar Cambio de Estado", command=_actualizar, fg_color="#1F4E79", height=38
        )
        btn_update.pack(fill="x", padx=24, pady=(0, 16))
