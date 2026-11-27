import os
import sys
from datetime import date, timedelta

# Asegurar que la raíz del proyecto esté en el path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config.database import db
from controllers.auth_controller import AuthController
from controllers.catalogo_controller import CatalogoController
from controllers.cliente_controller import ClienteController
from controllers.prestamo_controller import PrestamoController
from controllers.reporte_controller import ReporteController
from utils.validators import Validators


def run_all_tests():
    print("=" * 70)
    print("INICIANDO PRUEBAS DE INTEGRACIÓN: SISTEMA DE GESTIÓN DE BIBLIOTECA")
    print("=" * 70)

    # 1. Conexión a Base de Datos
    print("\n[TEST 1] Conexión a SQL Server:")
    ok, msg = db.test_connection()
    assert ok, f"Fallo al conectar: {msg}"
    print("  ✓ Conexión exitosa a SQL Server:", msg)

    # 2. Autenticación con Bcrypt
    print("\n[TEST 2] Autenticación y Seguridad (Bcrypt):")
    auth_ctrl = AuthController()

    # Login exitoso admin
    ok, user, msg = auth_ctrl.login("admin", "admin123")
    assert ok and user is not None, f"Login falló: {msg}"
    assert user.es_admin, "El usuario debe ser Administrador"
    print(f"  ✓ Login exitoso: {user.nombre_completo} (Rol: {user.nombre_rol})")

    # Login exitoso bibliotecario
    ok, user_b, msg = auth_ctrl.login("biblio_am", "biblio123")
    assert ok and user_b is not None, f"Login falló: {msg}"
    assert user_b.es_bibliotecario, "El usuario debe ser Bibliotecario"
    print(f"  ✓ Login exitoso: {user_b.nombre_completo} (Rol: {user_b.nombre_rol})")

    # Login con contraseña errónea
    ok, bad_user, msg = auth_ctrl.login("admin", "clave_incorrecta")
    assert not ok, "Login no debe permitir contraseña errónea"
    print("  ✓ Rechazo correcto de contraseña incorrecta:", msg)

    # Re-establecer admin como usuario activo en sesión
    auth_ctrl.login("admin", "admin123")

    # 3. Catálogo y Vistas de Stock
    print("\n[TEST 3] Catálogo y Vista VW_CatalogoEdicionesStock:")
    cat_ctrl = CatalogoController()
    df_stock = cat_ctrl.get_catalogo_stock()
    assert not df_stock.empty, "La vista de stock no debe estar vacía"
    print(f"  ✓ Vista VW_CatalogoEdicionesStock cargada ({len(df_stock)} registros)")
    print("    Columnas:", list(df_stock.columns))

    ejemplares_disp = cat_ctrl.get_ejemplares_disponibles()
    print(f"  ✓ Ejemplares actualmente disponibles: {len(ejemplares_disp)}")

    # 4. Clientes y Validaciones
    print("\n[TEST 4] Clientes y Validación de DNI:")
    cli_ctrl = ClienteController()
    df_cli = cli_ctrl.get_clientes_df()
    assert not df_cli.empty, "La tabla de clientes no debe estar vacía"
    print(f"  ✓ Lectores cargados: {len(df_cli)}")

    # Validar DNI
    ok, vmsg = Validators.validate_dni("12345678")
    assert ok, "DNI de 8 dígitos debe ser válido"
    ok, vmsg = Validators.validate_dni("12345")
    assert not ok, "DNI corto debe ser rechazado"
    print("  ✓ Validador de DNI funcionando adecuadamente.")

    # 5. Préstamos y Triggers de SQL Server
    print("\n[TEST 5] Reglas de Negocio en SQL Server (Triggers):")
    prest_ctrl = PrestamoController()

    # Caso A: Intentar prestar a un cliente SUSPENDIDO
    # Buscamos un cliente suspendido
    clientes = cli_ctrl.get_clientes_lookup()
    cli_susp = next((c for c in clientes if c["estado"] == "Suspendido"), None)
    if cli_susp and ejemplares_disp:
        ok, error_msg = prest_ctrl.registrar_prestamo(
            id_cliente=cli_susp["id_cliente"],
            id_ejemplar=ejemplares_disp[0]["id_ejemplar"],
            dias_prestamo=7,
            observaciones="Prueba de trigger cliente suspendido",
        )
        assert not ok, "El trigger DEBE bloquear préstamos a clientes suspendidos"
        assert "SUSPENDIDO" in error_msg.upper(), f"Mensaje inesperado: {error_msg}"
        print("  ✓ Trigger TR_ValidarYPrestarEjemplar bloqueó correctamente a cliente suspendido:")
        print(f"    '{error_msg}'")

    # Caso B: Préstamo válido y devolución con liberación automática
    cli_hab = next((c for c in clientes if c["estado"] == "Habilitado"), None)
    if cli_hab and ejemplares_disp:
        ej_test = ejemplares_disp[0]
        id_ej = ej_test["id_ejemplar"]

        # Realizar préstamo
        ok_p, msg_p = prest_ctrl.registrar_prestamo(
            id_cliente=cli_hab["id_cliente"],
            id_ejemplar=id_ej,
            dias_prestamo=7,
            observaciones="Prueba automatizada de ciclo completo",
        )
        print("  ✓ Resultado de préstamo:", msg_p)

        # Verificar que el ejemplar ahora esté prestado
        # Buscamos el préstamo en VW_PrestamosActivos
        df_act = prest_ctrl.get_prestamos_activos_df()
        prest_activo = df_act[df_act["CodigoEjemplar"] == ej_test["codigo_ejemplar"]]
        assert not prest_activo.empty, "El préstamo debe figurar en VW_PrestamosActivos"
        id_prestamo_creado = int(prest_activo.iloc[0]["IdPrestamo"])
        print(f"  ✓ Préstamo activo encontrado con ID: {id_prestamo_creado}")

        # Caso C: Intentar prestar de nuevo el mismo ejemplar (ya prestado)
        ok_dup, err_dup = prest_ctrl.registrar_prestamo(
            id_cliente=cli_hab["id_cliente"],
            id_ejemplar=id_ej,
            dias_prestamo=5,
            observaciones="Prueba duplicada",
        )
        assert not ok_dup, "El trigger DEBE bloquear ejemplar no disponible"
        print("  ✓ Trigger TR_ValidarYPrestarEjemplar bloqueó correctamente ejemplar ya prestado:")
        print(f"    '{err_dup}'")

        # Devolución: Trigger TR_DevolverEjemplar debe liberar el ejemplar a 'Disponible'
        ok_dev, msg_dev = prest_ctrl.devolver_prestamo(id_prestamo_creado, "Devuelto en prueba")
        assert ok_dev, f"Fallo al devolver: {msg_dev}"
        print("  ✓ Devolución completada:", msg_dev)

        # Verificar que el ejemplar volvió a estar disponible
        disp_ahora = cat_ctrl.get_ejemplares_disponibles()
        esta_disp = any(e["id_ejemplar"] == id_ej for e in disp_ahora)
        assert esta_disp, "El ejemplar debe volver a figurar como Disponible tras la devolución"
        print("  ✓ Trigger TR_DevolverEjemplar restauró automáticamente el estado a 'Disponible'.")

    # 6. Reportes y Exportación a Excel con Openpyxl
    print("\n[TEST 6] Generador de Reportes y Exportación a Excel (.xlsx):")
    rep_ctrl = ReporteController()
    kpis = rep_ctrl.get_dashboard_kpis()
    print("  ✓ KPIs calculados exitosamente:", kpis)

    os.makedirs("reportes_generados", exist_ok=True)
    test_excel_path = os.path.join("reportes_generados", "test_reporte_catalogo.xlsx")
    ok_exp, msg_exp = rep_ctrl.exportar_reporte_excel("catalogo", test_excel_path)
    assert ok_exp and os.path.exists(test_excel_path), f"Fallo en exportación: {msg_exp}"
    print(f"  ✓ Archivo Excel generado y formateado exitosamente en: {test_excel_path}")
    print(f"    Tamaño del archivo: {os.path.getsize(test_excel_path)} bytes")

    print("\n" + "=" * 70)
    print("¡TODAS LAS PRUEBAS DE INTEGRACIÓN PASARON EXITOSAMENTE (100% OK)!")
    print("=" * 70)


if __name__ == "__main__":
    run_all_tests()
