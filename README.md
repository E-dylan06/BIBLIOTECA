# Sistema de Gestión de Biblioteca (Escritorio)

Aplicación de escritorio para la gestión operativa y administrativa de una biblioteca interna, construida bajo el patrón **Modelo - Vista - Controlador (MVC) + Capa DAO** en **Python 3.10+**, interfaz con **CustomTkinter** y gobernada por la base de datos relacional **Microsoft SQL Server (3FN)**.

---

## 🏛 Arquitectura del Proyecto

```text
BIBLIOTECA/
│
├── .env                        # Credenciales SQL Server (DB_SERVER, DB_NAME, DB_USER, DB_PASS, DB_DRIVER)
├── requirements.txt            # Dependencias del proyecto
├── main.py                     # Punto de entrada: inicializa conexión, LoginView y MainWindow
├── run.bat                     # Lanzador rápido en Windows
│
├── config/
│   └── database.py             # Conexión pyodbc (Patrón Singleton y Context Manager con rollback/commit)
│
├── models/                     # CAPA MODELO: Entidades + Acceso a Datos (DAO) + Procesamiento Pandas
│   ├── entities/               # Clases DTO (Usuario, Rol, Cliente, Libro, LibroEdicion, Ejemplar, Prestamo)
│   └── dao/                    # Consultas SQL parametrizadas y retorno de DataFrames (pd.read_sql)
│       ├── base_dao.py         # Métodos utilitarios y lectura segura de DataFrames
│       ├── usuario_dao.py      # Autenticación segura y lectura de usuarios
│       ├── catalogo_dao.py     # Consultas sobre Libros, Ediciones, Ejemplares y VW_CatalogoEdicionesStock
│       ├── cliente_dao.py      # Operaciones sobre lectores y estado Habilitado/Suspendido
│       ├── prestamo_dao.py     # Gestión de préstamos, devoluciones y VW_PrestamosActivos
│       └── reporte_dao.py      # Extracción de DataFrames para KPIs y analítica
│
├── controllers/                # CAPA CONTROLADOR: Lógica de aplicación, validaciones y puente Vista-Modelo
│   ├── auth_controller.py      # Gestión de sesión activa y login con bcrypt
│   ├── catalogo_controller.py  # Flujo de libros, ediciones y ejemplares físicos
│   ├── cliente_controller.py   # Registro, edición y suspensión de lectores
│   ├── prestamo_controller.py  # Validación de préstamos y captura de RAISERROR de Triggers
│   └── reporte_controller.py   # Métricas y exportación a archivos Excel
│
├── views/                      # CAPA VISTA: Interfaz gráfica moderna con CustomTkinter (sin SQL directo)
│   ├── login_view.py           # Ventana de acceso con autenticación encriptada
│   ├── main_window.py          # Contenedor principal con barra lateral de navegación y control por rol
│   ├── frames/
│   │   ├── dashboard_frame.py  # Tarjetas KPI de stock, prestados, no operativos y préstamos urgentes
│   │   ├── catalogo_frame.py   # Catálogo consolidado con stock y gestión de copias físicas
│   │   ├── prestamos_frame.py  # Registro de préstamos y devoluciones con liberación automática
│   │   ├── clientes_frame.py   # CRUD de lectores con suspensión/habilitación inmediata
│   │   └── reportes_frame.py   # Filtro en memoria con Pandas y exportación a Excel (.xlsx)
│   └── components/             # Componentes visuales reutilizables
│       ├── table_view.py       # Wrapper de ttk.Treeview estilizado con barras de scroll
│       ├── stat_card.py        # Tarjetas de métricas visuales para el Dashboard
│       └── alerts.py           # Cuadros de diálogo y confirmaciones modales
│
├── utils/
│   ├── excel_exporter.py       # Exportación profesional a Excel (.xlsx) con openpyxl (estilos, anchos)
│   └── validators.py           # Validaciones de entrada (DNI peruano 8 dígitos, ISBN, enteros, correo)
│
├── database/
│   └── schema.sql              # Script DDL/DML de respaldo para recreación de la base de datos 3FN
│
└── tests/
    └── test_system.py          # Suite de pruebas automatizadas de integración end-to-end
```

---

## 🔒 Reglas de Negocio en SQL Server (Integridad y Triggers)

* **Trigger `TR_ValidarYPrestarEjemplar` (`INSTEAD OF INSERT` en `Prestamos`):**
  1. Bloquea el préstamo si el lector se encuentra **`Suspendido`**.
  2. Bloquea el préstamo si el ejemplar físico no está en estado **`Disponible`** (ej. `Prestado`, `Dañado`, `Mantenimiento`, `Baja`).
  3. Bloquea el préstamo si el lector ya tiene un préstamo **`Activo`** de esa misma **`IdEdicion`**.
  4. En éxito, inserta el préstamo y actualiza automáticamente el ejemplar a estado **`Prestado`**.
  5. En caso de violación, dispara un `RAISERROR` con código de error `16` que el controlador en Python captura limpiamente para notificar al usuario.

* **Trigger `TR_DevolverEjemplar` (`AFTER UPDATE` en `Prestamos`):**
  * Al actualizar `IdEstado` del préstamo a `Devuelto`, libera automáticamente el ejemplar físico a `Disponible`.

* **Vistas Preconstruidas:**
  * `VW_CatalogoEdicionesStock`: Proyecta autores concatenados (`STRING_AGG`), conteos de ejemplares físicos, copias disponibles, prestadas, no operativas y estado general de disponibilidad (`Disponible` / `Agotado`).
  * `VW_PrestamosActivos`: Lista los préstamos en curso y atrasados con datos consolidados de lector, copia física y bibliotecario.

---

## 👥 Credenciales de Prueba

| Usuario | Contraseña | Rol | Privilegios |
| :--- | :--- | :--- | :--- |
| `admin` | `admin123` | **Administrador** | Acceso total al sistema, catálogo, lectores, préstamos y reportes |
| `biblio_am` | `biblio123` | **Bibliotecario** | Gestión operativa de préstamos, devoluciones, catálogo y lectores |

*Nota: Las contraseñas se almacenan y verifican con cifrado unidireccional seguro mediante `bcrypt`.*

---

## 🚀 Puesta en Marcha

1. **Activar Entorno Virtual:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Ejecutar Pruebas Automatizadas de Integración:**
   ```powershell
   python tests/test_system.py
   ```

3. **Iniciar la Aplicación de Escritorio:**
   ```powershell
   python main.py
   ```
   *O hacer doble clic en `run.bat`.*
