import os
import sys
import unittest
import pandas as pd
from datetime import date, datetime

# Asegurar path raíz
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config.database import db
from controllers.auth_controller import AuthController
from controllers.catalogo_controller import CatalogoController
from controllers.cliente_controller import ClienteController
from controllers.prestamo_controller import PrestamoController
from controllers.reporte_controller import ReporteController


class FullSystemTestSuite(unittest.TestCase):
    """Pruebas exhaustivas de todas las funciones del sistema."""

    @classmethod
    def setUpClass(cls):
        cls.auth_ctrl = AuthController()
        cls.cat_ctrl = CatalogoController()
        cls.cli_ctrl = ClienteController()
        cls.pres_ctrl = PrestamoController()
        cls.rep_ctrl = ReporteController()

    def test_01_database_connection(self):
        """Verificar conectividad básica y singleton."""
        ok, msg = db.test_connection()
        self.assertTrue(ok, f"Fallo de conexión: {msg}")

    def test_02_auth_controller_functions(self):
        """Verificar todas las funciones de AuthController."""
        # Login correcto Admin
        ok, user, msg = self.auth_ctrl.login("admin", "admin123")
        self.assertTrue(ok, msg)
        self.assertIsNotNone(user)
        self.assertTrue(self.auth_ctrl.es_admin())
        self.assertFalse(self.auth_ctrl.es_bibliotecario())
        self.assertEqual(self.auth_ctrl.get_current_user().username, "admin")

        # Logout
        self.auth_ctrl.logout()
        self.assertIsNone(self.auth_ctrl.get_current_user())

        # Login Bibliotecario
        ok, user, msg = self.auth_ctrl.login("biblio_am", "biblio123")
        self.assertTrue(ok, msg)
        self.assertFalse(self.auth_ctrl.es_admin())
        self.assertTrue(self.auth_ctrl.es_bibliotecario())

        # Login con contraseña errónea
        ok, user, msg = self.auth_ctrl.login("admin", "WrongPassword!")
        self.assertFalse(ok)
        self.assertIn("incorrectos", msg.lower())

        # Login con usuario inexistente
        ok, user, msg = self.auth_ctrl.login("no_existe_9999", "123")
        self.assertFalse(ok)

        # Dejar sesión activa de admin para operaciones dependientes de usuario
        self.auth_ctrl.login("admin", "admin123")

    def test_03_catalogo_controller_read_functions(self):
        """Verificar funciones de lectura y catálogos auxiliares."""
        df_cat = self.cat_ctrl.get_catalogo_df()
        self.assertIsInstance(df_cat, pd.DataFrame)
        self.assertFalse(df_cat.empty)

        # Filtro de búsqueda y categoría
        df_filtered = self.cat_ctrl.get_catalogo_df(search="Bases", id_categoria=1)
        self.assertIsInstance(df_filtered, pd.DataFrame)

        cats = self.cat_ctrl.get_categorias()
        self.assertIsInstance(cats, list)
        self.assertGreater(len(cats), 0)

        edits = self.cat_ctrl.get_editoriales()
        self.assertIsInstance(edits, list)
        self.assertGreater(len(edits), 0)

        idiomas = self.cat_ctrl.get_idiomas()
        self.assertIsInstance(idiomas, list)
        self.assertGreater(len(idiomas), 0)

        autores = self.cat_ctrl.get_autores()
        self.assertIsInstance(autores, list)
        self.assertGreater(len(autores), 0)

        estados_ej = self.cat_ctrl.get_estados_ejemplares()
        self.assertIsInstance(estados_ej, list)
        self.assertGreater(len(estados_ej), 0)

        lookup_ed = self.cat_ctrl.get_ediciones_lookup()
        self.assertIsInstance(lookup_ed, list)
        self.assertGreater(len(lookup_ed), 0)

        ej_disp = self.cat_ctrl.get_ejemplares_disponibles()
        self.assertIsInstance(ej_disp, list)

        # Verificación de existencia de ISBN
        self.assertTrue(self.cat_ctrl.existe_isbn("978-8448190330"))
        self.assertFalse(self.cat_ctrl.existe_isbn("999-9999999999"))

    def test_04_catalogo_controller_write_functions(self):
        """Verificar registro de nueva obra con edición y ejemplar."""
        import random
        rnd_suffix = random.randint(10000, 99999)
        test_isbn = f"978-000-{rnd_suffix}-1"

        cats = self.cat_ctrl.get_categorias()
        edits = self.cat_ctrl.get_editoriales()
        idiomas = self.cat_ctrl.get_idiomas()
        autores = self.cat_ctrl.get_autores()

        ok, msg = self.cat_ctrl.registrar_libro_con_edicion(
            titulo=f"Libro Prueba Automatizada {rnd_suffix}",
            id_categoria=cats[0].id_categoria,
            id_editorial=edits[0].id_editorial,
            id_idioma=idiomas[0].id_idioma,
            isbn=test_isbn,
            numero_edicion="1ra Edición",
            anio_publicacion_str="2025",
            numero_paginas_str="320",
            resumen="Resumen de prueba unitaria",
            resena="Reseña de prueba",
            id_autores=[autores[0].id_autor],
        )
        self.assertTrue(ok, f"Error al registrar obra: {msg}")

        # Intentar registrar el mismo ISBN para verificar validación
        ok_dup, msg_dup = self.cat_ctrl.registrar_libro_con_edicion(
            titulo=f"Libro Duplicado {rnd_suffix}",
            id_categoria=cats[0].id_categoria,
            id_editorial=edits[0].id_editorial,
            id_idioma=idiomas[0].id_idioma,
            isbn=test_isbn,
            numero_edicion="1ra Edición",
        )
        self.assertFalse(ok_dup, "Debe rechazar ISBN duplicado")

        # Obtener la edición recién creada para registrar ejemplar
        lookup_ed = self.cat_ctrl.get_ediciones_lookup()
        ed_match = next((e for e in lookup_ed if test_isbn in e["display"]), None)
        self.assertIsNotNone(ed_match)

        test_codigo_ej = f"EJ-TEST-{rnd_suffix}"
        estados = self.cat_ctrl.get_estados_ejemplares()
        id_est_disp = next((e.id_estado for e in estados if e.nombre_estado == "Disponible"), 1)

        ok_ej, msg_ej = self.cat_ctrl.registrar_ejemplar(
            id_edicion=ed_match["id_edicion"],
            codigo_ejemplar=test_codigo_ej,
            ubicacion_estante="Estante Test-Unitario",
            id_estado=id_est_disp,
            observacion="Ejemplar de prueba para suite",
        )
        self.assertTrue(ok_ej, f"Error al registrar ejemplar: {msg_ej}")

        # Cambiar estado del ejemplar
        id_est_danado = next((e.id_estado for e in estados if e.nombre_estado == "Dañado"), 3)
        with db.session() as cursor:
            cursor.execute("SELECT IdEjemplar FROM Ejemplares WHERE CodigoEjemplar = ?", (test_codigo_ej,))
            row_id = cursor.fetchone()
            self.assertIsNotNone(row_id)
            id_ej_creado = row_id[0]

        ok_cambio, msg_cambio = self.cat_ctrl.cambiar_estado_ejemplar(
            id_ejemplar=id_ej_creado,
            id_nuevo_estado=id_est_danado,
            observacion="Marcado como dañado para prueba",
        )
        self.assertTrue(ok_cambio, msg_cambio)

        # Restaurar a disponible
        ok_rest, msg_rest = self.cat_ctrl.cambiar_estado_ejemplar(
            id_ejemplar=id_ej_creado,
            id_nuevo_estado=id_est_disp,
            observacion="Restaurado a disponible",
        )
        self.assertTrue(ok_rest, msg_rest)

    def test_05_cliente_controller_functions(self):
        """Verificar lectura, registro, actualización y cambio de estado de clientes."""
        import random
        rnd_dni = f"{random.randint(10000000, 89999999)}"

        estados = self.cli_ctrl.get_estados_clientes()
        self.assertGreater(len(estados), 0)
        id_hab = next((e.id_estado for e in estados if e.nombre_estado == "Habilitado"), 10)
        id_susp = next((e.id_estado for e in estados if e.nombre_estado == "Suspendido"), 11)

        # 1. Registrar cliente nuevo
        ok, msg = self.cli_ctrl.registrar_cliente(
            dni=rnd_dni,
            nombres="Prueba Auto",
            apellidos="Test Suite",
            telefono="999888777",
            correo=f"test_{rnd_dni}@biblioteca.edu.pe",
            id_estado=id_hab,
        )
        self.assertTrue(ok, f"Error al registrar cliente: {msg}")

        # 2. Validación de DNI duplicado
        ok_dup, msg_dup = self.cli_ctrl.registrar_cliente(
            dni=rnd_dni,
            nombres="Duplicado",
            apellidos="Test",
        )
        self.assertFalse(ok_dup, "Debe rechazar DNI duplicado")

        # 3. Validación de DNI inválido (menos de 8 dígitos)
        ok_bad, msg_bad = self.cli_ctrl.registrar_cliente(
            dni="1234",
            nombres="Invalido",
            apellidos="Test",
        )
        self.assertFalse(ok_bad)

        # 4. Obtener cliente y actualizarlo
        with db.session() as cursor:
            cursor.execute("SELECT IdCliente FROM Clientes WHERE DNI = ?", (rnd_dni,))
            id_cli = cursor.fetchone()[0]

        ok_upd, msg_upd = self.cli_ctrl.actualizar_cliente(
            id_cliente=id_cli,
            dni=rnd_dni,
            nombres="Prueba Auto Actualizada",
            apellidos="Test Suite Modificado",
            telefono="911222333",
            correo=f"mod_{rnd_dni}@test.com",
            id_estado=id_hab,
        )
        self.assertTrue(ok_upd, msg_upd)

        # 5. Cambiar estado a suspendido y de vuelta a habilitado
        ok_susp, msg_susp = self.cli_ctrl.cambiar_estado(id_cli, id_susp)
        self.assertTrue(ok_susp, msg_susp)

        ok_rehab, msg_rehab = self.cli_ctrl.cambiar_estado(id_cli, id_hab)
        self.assertTrue(ok_rehab, msg_rehab)

        # 6. Lookup de clientes
        lookup = self.cli_ctrl.get_clientes_lookup()
        self.assertIsInstance(lookup, list)
        self.assertTrue(any(c["id_cliente"] == id_cli for c in lookup))

        # 7. DataFrame de clientes
        df_cli = self.cli_ctrl.get_clientes_df(search=rnd_dni)
        self.assertFalse(df_cli.empty)

    def test_06_prestamo_controller_functions_and_triggers(self):
        """Verificar registro de préstamo, bloqueo de triggers, devolución e historial."""
        # Tomar un lector habilitado y un ejemplar disponible
        clientes = self.cli_ctrl.get_clientes_lookup()
        cli_hab = next((c for c in clientes if "HABILITADO" in c["display"].upper()), None)
        self.assertIsNotNone(cli_hab, "Se requiere al menos un lector habilitado")

        ejemplares = self.cat_ctrl.get_ejemplares_disponibles()
        self.assertGreater(len(ejemplares), 0, "Se requiere al menos un ejemplar disponible")
        ej_target = ejemplares[0]

        # 1. Registrar préstamo exitoso
        ok, msg = self.pres_ctrl.registrar_prestamo(
            id_cliente=cli_hab["id_cliente"],
            id_ejemplar=ej_target["id_ejemplar"],
            dias_prestamo=7,
            observaciones="Prueba de suite automatizada",
        )
        self.assertTrue(ok, f"Fallo al registrar préstamo: {msg}")

        # 2. Intentar prestar el MISMO ejemplar (Debe bloquearlo el Trigger TR_ValidarYPrestarEjemplar)
        ok_bloq, msg_bloq = self.pres_ctrl.registrar_prestamo(
            id_cliente=cli_hab["id_cliente"],
            id_ejemplar=ej_target["id_ejemplar"],
            dias_prestamo=7,
        )
        self.assertFalse(ok_bloq, "El trigger debe impedir prestar un ejemplar no disponible")
        self.assertTrue("no está disponible" in msg_bloq.lower() or "denegada" in msg_bloq.lower())

        # 3. Obtener préstamo activo generado
        df_activos = self.pres_ctrl.get_prestamos_activos_df()
        self.assertIsInstance(df_activos, pd.DataFrame)
        match_p = df_activos[df_activos["CodigoEjemplar"] == ej_target["codigo_ejemplar"]]
        self.assertFalse(match_p.empty)
        id_prestamo_gen = int(match_p.iloc[0]["IdPrestamo"])

        # 4. Devolver préstamo (Trigger TR_DevolverEjemplar libera el ejemplar físico)
        ok_dev, msg_dev = self.pres_ctrl.devolver_prestamo(
            id_prestamo=id_prestamo_gen,
            observaciones="Devuelto en óptimas condiciones por suite automatizada",
        )
        self.assertTrue(ok_dev, f"Fallo al devolver préstamo: {msg_dev}")

        # 5. Comprobar que el ejemplar volvió a estar Disponible
        with db.session() as cursor:
            cursor.execute(
                "SELECT s.NombreEstado FROM Ejemplares e JOIN Estados s ON e.IdEstado = s.IdEstado WHERE e.IdEjemplar = ?",
                (ej_target["id_ejemplar"],),
            )
            est_fisico = cursor.fetchone()[0]
            self.assertEqual(est_fisico, "Disponible", "El trigger debe restaurar el estado a Disponible")

        # 6. Historial de préstamos
        df_hist = self.pres_ctrl.get_historial_df()
        self.assertIsInstance(df_hist, pd.DataFrame)
        self.assertFalse(df_hist.empty)

    def test_07_reporte_controller_and_excel(self):
        """Verificar KPIs del Dashboard, DataFrames de reportes y exportación Excel."""
        kpis = self.rep_ctrl.get_dashboard_kpis()
        self.assertIsInstance(kpis, dict)
        self.assertIn("total_obras", kpis)
        self.assertIn("total_ejemplares", kpis)
        self.assertIn("disponibles", kpis)
        self.assertIn("prestados", kpis)
        self.assertIn("no_operativos", kpis)
        self.assertIn("prestamos_activos", kpis)

        # Consistencia: Disponibles + Prestados + NoOperativos == TotalEjemplares
        suma_ejemplares = kpis["disponibles"] + kpis["prestados"] + kpis["no_operativos"]
        self.assertEqual(
            suma_ejemplares,
            kpis["total_ejemplares"],
            f"Discrepancia en stock físico: {kpis}",
        )

        # DataFrames de los distintos tipos de reporte
        for tipo in ["catalogo", "prestamos_activos", "historial_prestamos", "clientes"]:
            df_rep = self.rep_ctrl.get_reporte_df(tipo)
            self.assertIsInstance(df_rep, pd.DataFrame, f"Error al generar DataFrame de {tipo}")

        # Exportación a Excel
        os.makedirs("reportes_generados", exist_ok=True)
        excel_path = os.path.join("reportes_generados", "test_suite_export.xlsx")
        ok_excel, msg_excel = self.rep_ctrl.exportar_excel("catalogo", excel_path)
        self.assertTrue(ok_excel, msg_excel)
        self.assertTrue(os.path.exists(excel_path))
        self.assertGreater(os.path.getsize(excel_path), 1000)

    def test_08_views_and_components_imports(self):
        """Verificar compilación e instanciación de clases de la vista."""
        from views.components.searchable_combobox import SearchableComboBox
        from views.components.table_view import TableView
        from views.components.stat_card import StatCard
        from views.components.alerts import Alerts
        from views.components.cliente_modal import ClienteFormModal

        from views.frames.dashboard_frame import DashboardFrame
        from views.frames.catalogo_frame import CatalogoFrame
        from views.frames.prestamos_frame import PrestamosFrame
        from views.frames.clientes_frame import ClientesFrame
        from views.frames.reportes_frame import ReportesFrame

        from views.login_view import LoginView
        from views.main_window import MainWindow

        self.assertIsNotNone(SearchableComboBox)
        self.assertIsNotNone(TableView)
        self.assertIsNotNone(StatCard)
        self.assertIsNotNone(Alerts)
        self.assertIsNotNone(ClienteFormModal)
        self.assertIsNotNone(DashboardFrame)
        self.assertIsNotNone(CatalogoFrame)
        self.assertIsNotNone(PrestamosFrame)
        self.assertIsNotNone(ClientesFrame)
        self.assertIsNotNone(ReportesFrame)
        self.assertIsNotNone(LoginView)
        self.assertIsNotNone(MainWindow)


if __name__ == "__main__":
    print("=" * 70)
    print("EJECUTANDO SUITE EXHAUSTIVA DE TODAS LAS FUNCIONES DEL SISTEMA")
    print("=" * 70)
    suite = unittest.TestLoader().loadTestsFromTestCase(FullSystemTestSuite)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("\n" + "=" * 70)
        print("RESULTADO: 100% DE LAS FUNCIONES SE EJECUTARON CORRECTAMENTE")
        print("=" * 70)
        sys.exit(0)
    else:
        print("\n" + "=" * 70)
        print("RESULTADO: SE ENCONTRARON FALLOS EN LA SUITE")
        print("=" * 70)
        sys.exit(1)
