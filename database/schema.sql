-- ============================================================================
-- SCRIPT DE CREACIÓN Y POBLADO: BibliotecaNormalizada (SQL Server 2017+)
-- Modelo Normalizado en 3FN con Triggers, Vistas y Datos Iniciales
-- ============================================================================

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'BibliotecaNormalizada')
BEGIN
    CREATE DATABASE BibliotecaNormalizada;
END
GO

USE BibliotecaNormalizada;
GO

-- 1. TABLA: Roles de Sistema
IF OBJECT_ID('dbo.Roles', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Roles (
        IdRol INT IDENTITY(1,1) PRIMARY KEY,
        NombreRol NVARCHAR(50) NOT NULL UNIQUE,
        Descripcion NVARCHAR(200) NULL
    );
END
GO

-- 2. TABLA: Usuarios (Personal interno)
IF OBJECT_ID('dbo.Usuarios', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Usuarios (
        IdUsuario INT IDENTITY(1,1) PRIMARY KEY,
        NombreCompleto NVARCHAR(150) NOT NULL,
        NombreUsuario NVARCHAR(50) NOT NULL UNIQUE,
        ContrasenaHash VARCHAR(255) NOT NULL,
        IdRol INT NOT NULL FOREIGN KEY REFERENCES dbo.Roles(IdRol),
        Activo BIT NOT NULL DEFAULT 1,
        FechaCreacion DATETIME NOT NULL DEFAULT GETDATE()
    );
END
GO

-- 3. TABLA: Estados (Catálogo centralizado segmentado por TablaRelacionada)
IF OBJECT_ID('dbo.Estados', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Estados (
        IdEstado INT IDENTITY(1,1) PRIMARY KEY,
        NombreEstado NVARCHAR(50) NOT NULL,
        TablaRelacionada NVARCHAR(50) NOT NULL, -- 'Ejemplares', 'Prestamos', 'Clientes'
        Descripcion NVARCHAR(200) NULL,
        CONSTRAINT UQ_Estado_Tabla UNIQUE (NombreEstado, TablaRelacionada)
    );
END
GO

-- 4. TABLA: Clientes (Lectores externos)
IF OBJECT_ID('dbo.Clientes', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Clientes (
        IdCliente INT IDENTITY(1,1) PRIMARY KEY,
        DNI VARCHAR(20) NOT NULL UNIQUE,
        NombreCompleto NVARCHAR(150) NOT NULL,
        Telefono VARCHAR(20) NULL,
        Email VARCHAR(100) NULL,
        Direccion NVARCHAR(200) NULL,
        IdEstado INT NOT NULL FOREIGN KEY REFERENCES dbo.Estados(IdEstado),
        FechaRegistro DATETIME NOT NULL DEFAULT GETDATE()
    );
END
GO

-- 5. TABLA: Categorías
IF OBJECT_ID('dbo.Categorias', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Categorias (
        IdCategoria INT IDENTITY(1,1) PRIMARY KEY,
        NombreCategoria NVARCHAR(100) NOT NULL UNIQUE,
        Descripcion NVARCHAR(250) NULL
    );
END
GO

-- 6. TABLA: Editoriales
IF OBJECT_ID('dbo.Editoriales', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Editoriales (
        IdEditorial INT IDENTITY(1,1) PRIMARY KEY,
        NombreEditorial NVARCHAR(100) NOT NULL UNIQUE,
        Pais NVARCHAR(100) NULL
    );
END
GO

-- 7. TABLA: Idiomas
IF OBJECT_ID('dbo.Idiomas', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Idiomas (
        IdIdioma INT IDENTITY(1,1) PRIMARY KEY,
        NombreIdioma NVARCHAR(50) NOT NULL UNIQUE,
        CodigoISO VARCHAR(10) NULL
    );
END
GO

-- 8. TABLA: Autores
IF OBJECT_ID('dbo.Autores', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Autores (
        IdAutor INT IDENTITY(1,1) PRIMARY KEY,
        Nombre NVARCHAR(100) NOT NULL,
        Apellido NVARCHAR(100) NOT NULL,
        Nacionalidad NVARCHAR(100) NULL
    );
END
GO

-- 9. TABLA: Libros (Obra conceptual)
IF OBJECT_ID('dbo.Libros', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Libros (
        IdLibro INT IDENTITY(1,1) PRIMARY KEY,
        Titulo NVARCHAR(200) NOT NULL,
        IdCategoria INT NOT NULL FOREIGN KEY REFERENCES dbo.Categorias(IdCategoria)
    );
END
GO

-- 10. TABLA: LibroEdiciones (Versión comercial)
IF OBJECT_ID('dbo.LibroEdiciones', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.LibroEdiciones (
        IdEdicion INT IDENTITY(1,1) PRIMARY KEY,
        IdLibro INT NOT NULL FOREIGN KEY REFERENCES dbo.Libros(IdLibro),
        IdEditorial INT NOT NULL FOREIGN KEY REFERENCES dbo.Editoriales(IdEditorial),
        IdIdioma INT NOT NULL FOREIGN KEY REFERENCES dbo.Idiomas(IdIdioma),
        ISBN VARCHAR(20) NOT NULL UNIQUE,
        NumeroEdicion INT NOT NULL DEFAULT 1,
        AnioPublicacion INT NOT NULL,
        Resumen NVARCHAR(MAX) NULL,
        ResenaEditorial NVARCHAR(MAX) NULL
    );
END
GO

-- 11. TABLA: EdicionAutores (Relación N:M entre LibroEdiciones y Autores)
IF OBJECT_ID('dbo.EdicionAutores', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.EdicionAutores (
        IdEdicion INT NOT NULL FOREIGN KEY REFERENCES dbo.LibroEdiciones(IdEdicion) ON DELETE CASCADE,
        IdAutor INT NOT NULL FOREIGN KEY REFERENCES dbo.Autores(IdAutor),
        RolAutor NVARCHAR(50) NOT NULL DEFAULT 'Autor Principal', -- 'Autor Principal', 'Coautor', 'Ilustrador', 'Traductor'
        PRIMARY KEY (IdEdicion, IdAutor)
    );
END
GO

-- 12. TABLA: Ejemplares (Inventario físico real)
IF OBJECT_ID('dbo.Ejemplares', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Ejemplares (
        IdEjemplar INT IDENTITY(1,1) PRIMARY KEY,
        IdEdicion INT NOT NULL FOREIGN KEY REFERENCES dbo.LibroEdiciones(IdEdicion),
        CodigoEjemplar VARCHAR(50) NOT NULL UNIQUE, -- ej. 'EJ-0001'
        UbicacionEstante VARCHAR(50) NOT NULL,
        IdEstado INT NOT NULL FOREIGN KEY REFERENCES dbo.Estados(IdEstado),
        ObservacionFisica NVARCHAR(500) NULL
    );
END
GO

-- 13. TABLA: Prestamos (Operación de préstamo y devolución)
IF OBJECT_ID('dbo.Prestamos', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Prestamos (
        IdPrestamo INT IDENTITY(1,1) PRIMARY KEY,
        IdCliente INT NOT NULL FOREIGN KEY REFERENCES dbo.Clientes(IdCliente),
        IdEjemplar INT NOT NULL FOREIGN KEY REFERENCES dbo.Ejemplares(IdEjemplar),
        IdUsuarioRegistro INT NOT NULL FOREIGN KEY REFERENCES dbo.Usuarios(IdUsuario),
        FechaPrestamo DATETIME NOT NULL DEFAULT GETDATE(),
        FechaDevolucionEsperada DATETIME NOT NULL,
        FechaDevolucionReal DATETIME NULL,
        IdEstado INT NOT NULL FOREIGN KEY REFERENCES dbo.Estados(IdEstado),
        Observaciones NVARCHAR(500) NULL
    );
END
GO

-- ============================================================================
-- VISTAS PRECONSTRUIDAS
-- ============================================================================

-- Vista: VW_CatalogoEdicionesStock
CREATE OR ALTER VIEW dbo.VW_CatalogoEdicionesStock
AS
SELECT 
    le.IdEdicion,
    le.IdLibro,
    l.Titulo,
    c.NombreCategoria AS Categoria,
    ed.NombreEditorial AS Editorial,
    i.NombreIdioma AS Idioma,
    le.ISBN,
    le.NumeroEdicion,
    le.AnioPublicacion,
    le.Resumen,
    le.ResenaEditorial,
    ISNULL(
        (
            SELECT STRING_AGG(a.Nombres + ' ' + a.Apellidos, ', ')
            FROM dbo.EdicionAutores ea
            JOIN dbo.Autores a ON ea.IdAutor = a.IdAutor
            WHERE ea.IdEdicion = le.IdEdicion
        ),
        'Sin autor asignado'
    ) AS Autores,
    ISNULL(stock.TotalEjemplaresFisicos, 0) AS TotalEjemplaresFisicos,
    ISNULL(stock.Disponibles, 0) AS Disponibles,
    ISNULL(stock.Prestados, 0) AS Prestados,
    ISNULL(stock.NoOperativos, 0) AS NoOperativos,
    CASE 
        WHEN ISNULL(stock.Disponibles, 0) > 0 THEN 'Disponible'
        ELSE 'Agotado'
    END AS EstadoDisponibilidad
FROM dbo.LibroEdiciones le
JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
JOIN dbo.Categorias c ON l.IdCategoria = c.IdCategoria
JOIN dbo.Editoriales ed ON le.IdEditorial = ed.IdEditorial
JOIN dbo.Idiomas i ON le.IdIdioma = i.IdIdioma
OUTER APPLY (
    SELECT 
        COUNT(ej.IdEjemplar) AS TotalEjemplaresFisicos,
        SUM(CASE WHEN est.NombreEstado = 'Disponible' THEN 1 ELSE 0 END) AS Disponibles,
        SUM(CASE WHEN est.NombreEstado = 'Prestado' THEN 1 ELSE 0 END) AS Prestados,
        SUM(CASE WHEN est.NombreEstado IN ('Dañado', 'Mantenimiento', 'En Reposición', 'Baja') THEN 1 ELSE 0 END) AS NoOperativos
    FROM dbo.Ejemplares ej
    JOIN dbo.Estados est ON ej.IdEstado = est.IdEstado
    WHERE ej.IdEdicion = le.IdEdicion
) stock;
GO

-- Vista: VW_PrestamosActivos
CREATE OR ALTER VIEW dbo.VW_PrestamosActivos
AS
SELECT 
    p.IdPrestamo,
    p.IdCliente,
    c.DNI AS ClienteDNI,
    c.NombreCompleto AS ClienteNombre,
    c.Telefono AS ClienteTelefono,
    c.Email AS ClienteEmail,
    p.IdEjemplar,
    ej.CodigoEjemplar,
    ej.UbicacionEstante,
    le.IdEdicion,
    l.Titulo AS LibroTitulo,
    le.ISBN,
    le.NumeroEdicion,
    p.IdUsuarioRegistro,
    u.NombreCompleto AS Bibliotecario,
    p.FechaPrestamo,
    p.FechaDevolucionEsperada,
    p.FechaDevolucionReal,
    p.IdEstado,
    est.NombreEstado AS EstadoPrestamo,
    p.Observaciones,
    DATEDIFF(day, p.FechaDevolucionEsperada, GETDATE()) AS DiasAtraso,
    CASE 
        WHEN est.NombreEstado = 'Atrasado' OR (est.NombreEstado = 'Activo' AND GETDATE() > p.FechaDevolucionEsperada)
        THEN 'Vencido'
        ELSE 'A tiempo'
    END AS SituacionPrestamo
FROM dbo.Prestamos p
JOIN dbo.Clientes c ON p.IdCliente = c.IdCliente
JOIN dbo.Ejemplares ej ON p.IdEjemplar = ej.IdEjemplar
JOIN dbo.LibroEdiciones le ON ej.IdEdicion = le.IdEdicion
JOIN dbo.Libros l ON le.IdLibro = l.IdLibro
JOIN dbo.Usuarios u ON p.IdUsuarioRegistro = u.IdUsuario
JOIN dbo.Estados est ON p.IdEstado = est.IdEstado
WHERE est.NombreEstado IN ('Activo', 'Atrasado');
GO

-- ============================================================================
-- TRIGGERS DE REGLAS DE NEGOCIO
-- ============================================================================

-- Trigger 1: TR_ValidarYPrestarEjemplar (INSTEAD OF INSERT en Prestamos)
CREATE OR ALTER TRIGGER dbo.TR_ValidarYPrestarEjemplar
ON dbo.Prestamos
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;

    -- Validar cliente suspendido
    IF EXISTS (
        SELECT 1 
        FROM inserted i
        JOIN dbo.Clientes c ON i.IdCliente = c.IdCliente
        JOIN dbo.Estados e ON c.IdEstado = e.IdEstado
        WHERE e.NombreEstado = 'Suspendido'
    )
    BEGIN
        RAISERROR('Operación denegada: El cliente se encuentra en estado SUSPENDIDO y no puede solicitar préstamos.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END

    -- Validar que el ejemplar esté Disponible
    IF EXISTS (
        SELECT 1 
        FROM inserted i
        JOIN dbo.Ejemplares ej ON i.IdEjemplar = ej.IdEjemplar
        JOIN dbo.Estados e ON ej.IdEstado = e.IdEstado
        WHERE e.NombreEstado <> 'Disponible'
    )
    BEGIN
        RAISERROR('Operación denegada: El ejemplar físico seleccionado no está DISPONIBLE para préstamo.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END

    -- Validar que el cliente no tenga ya un préstamo Activo de esa misma edición comercial
    IF EXISTS (
        SELECT 1 
        FROM inserted i
        JOIN dbo.Ejemplares ej_nuevo ON i.IdEjemplar = ej_nuevo.IdEjemplar
        JOIN dbo.Prestamos p_existente ON i.IdCliente = p_existente.IdCliente
        JOIN dbo.Ejemplares ej_existente ON p_existente.IdEjemplar = ej_existente.IdEjemplar
        JOIN dbo.Estados e_prest ON p_existente.IdEstado = e_prest.IdEstado
        WHERE ej_nuevo.IdEdicion = ej_existente.IdEdicion
          AND e_prest.NombreEstado IN ('Activo', 'Atrasado')
    )
    BEGIN
        RAISERROR('Operación denegada: El cliente ya posee un préstamo ACTIVO de esta misma edición.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END

    -- Obtener IdEstado 'Activo' para el préstamo si no viene especificado
    DECLARE @IdEstadoPrestamoActivo INT;
    SELECT @IdEstadoPrestamoActivo = IdEstado 
    FROM dbo.Estados 
    WHERE TablaRelacionada = 'Prestamos' AND NombreEstado = 'Activo';

    -- Obtener IdEstado 'Prestado' para el ejemplar físico
    DECLARE @IdEstadoEjemplarPrestado INT;
    SELECT @IdEstadoEjemplarPrestado = IdEstado 
    FROM dbo.Estados 
    WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Prestado';

    -- Inserción de los registros en Prestamos
    INSERT INTO dbo.Prestamos (
        IdCliente,
        IdEjemplar,
        IdUsuarioRegistro,
        FechaPrestamo,
        FechaDevolucionEsperada,
        FechaDevolucionReal,
        IdEstado,
        Observaciones
    )
    SELECT 
        i.IdCliente,
        i.IdEjemplar,
        i.IdUsuarioRegistro,
        ISNULL(i.FechaPrestamo, GETDATE()),
        i.FechaDevolucionEsperada,
        i.FechaDevolucionReal,
        ISNULL(i.IdEstado, @IdEstadoPrestamoActivo),
        i.Observaciones
    FROM inserted i;

    -- Actualización automática del estado del ejemplar a 'Prestado'
    UPDATE ej
    SET ej.IdEstado = @IdEstadoEjemplarPrestado
    FROM dbo.Ejemplares ej
    JOIN inserted i ON ej.IdEjemplar = i.IdEjemplar;

END;
GO

-- Trigger 2: TR_DevolverEjemplar (AFTER UPDATE en Prestamos)
CREATE OR ALTER TRIGGER dbo.TR_DevolverEjemplar
ON dbo.Prestamos
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF UPDATE(IdEstado)
    BEGIN
        DECLARE @IdEstadoEjemplarDisponible INT;
        SELECT @IdEstadoEjemplarDisponible = IdEstado 
        FROM dbo.Estados 
        WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Disponible';

        -- Si el estado del préstamo se actualizó a 'Devuelto'
        UPDATE ej
        SET ej.IdEstado = @IdEstadoEjemplarDisponible
        FROM dbo.Ejemplares ej
        JOIN inserted i ON ej.IdEjemplar = i.IdEjemplar
        JOIN dbo.Estados e_prest ON i.IdEstado = e_prest.IdEstado
        WHERE e_prest.NombreEstado = 'Devuelto';
    END
END;
GO

-- ============================================================================
-- POBLADO INICIAL DE DATOS (SEED DATA)
-- ============================================================================

-- Roles
IF NOT EXISTS (SELECT 1 FROM dbo.Roles WHERE NombreRol = 'Administrador')
    INSERT INTO dbo.Roles (NombreRol, Descripcion) VALUES ('Administrador', 'Control total administrativo del sistema');

IF NOT EXISTS (SELECT 1 FROM dbo.Roles WHERE NombreRol = 'Bibliotecario')
    INSERT INTO dbo.Roles (NombreRol, Descripcion) VALUES ('Bibliotecario', 'Gestión operativa de catálogo, lectores y préstamos');
GO

-- Estados
-- Para Ejemplares
IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Disponible')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Disponible', 'Ejemplares', 'Disponible para préstamo');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Prestado')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Prestado', 'Ejemplares', 'Prestado actualmente a un lector');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Dañado')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Dañado', 'Ejemplares', 'Presenta deterioro o daño físico');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Mantenimiento')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Mantenimiento', 'Ejemplares', 'En proceso de encuadernación o reparación');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'En Reposición')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('En Reposición', 'Ejemplares', 'En proceso de reposición de ejemplar');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Baja')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Baja', 'Ejemplares', 'Retirado definitivamente del catálogo');

-- Para Prestamos
IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Prestamos' AND NombreEstado = 'Activo')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Activo', 'Prestamos', 'Préstamo en curso dentro de fecha');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Prestamos' AND NombreEstado = 'Devuelto')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Devuelto', 'Prestamos', 'Ejemplar devuelto a la biblioteca');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Prestamos' AND NombreEstado = 'Atrasado')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Atrasado', 'Prestamos', 'Préstamo vencido sin devolución');

-- Para Clientes
IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Clientes' AND NombreEstado = 'Habilitado')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Habilitado', 'Clientes', 'Lector habilitado para solicitar préstamos');

IF NOT EXISTS (SELECT 1 FROM dbo.Estados WHERE TablaRelacionada = 'Clientes' AND NombreEstado = 'Suspendido')
    INSERT INTO dbo.Estados (NombreEstado, TablaRelacionada, Descripcion) VALUES ('Suspendido', 'Clientes', 'Lector temporalmente suspendido');
GO

-- Usuarios Iniciales: Contraseñas encriptadas con bcrypt
-- admin -> admin123  |  biblio -> biblio123
DECLARE @IdRolAdmin INT = (SELECT IdRol FROM dbo.Roles WHERE NombreRol = 'Administrador');
DECLARE @IdRolBiblio INT = (SELECT IdRol FROM dbo.Roles WHERE NombreRol = 'Bibliotecario');

IF NOT EXISTS (SELECT 1 FROM dbo.Usuarios WHERE NombreUsuario = 'admin')
    INSERT INTO dbo.Usuarios (NombreCompleto, NombreUsuario, ContrasenaHash, IdRol, Activo)
    VALUES ('Administrador del Sistema', 'admin', '$2b$12$2tckTZ1Udh0wyZ01akZ0peHETKPfRWlHrysND8UlvhMrJZ54NvRNu', @IdRolAdmin, 1);

IF NOT EXISTS (SELECT 1 FROM dbo.Usuarios WHERE NombreUsuario = 'bibliotecario')
    INSERT INTO dbo.Usuarios (NombreCompleto, NombreUsuario, ContrasenaHash, IdRol, Activo)
    VALUES ('Bibliotecario Operativo', 'bibliotecario', '$2b$12$Ta8gjTsA4zkacmCEey/M0.9aCMeU4FahBTVRia/WJefQIFTW85sBy', @IdRolBiblio, 1);
GO

-- Categorías
IF NOT EXISTS (SELECT 1 FROM dbo.Categorias WHERE NombreCategoria = 'Ingeniería de Software')
    INSERT INTO dbo.Categorias (NombreCategoria, Descripcion) VALUES 
    ('Ingeniería de Software', 'Arquitectura, diseño, metodologías y buenas prácticas de desarrollo'),
    ('Bases de Datos', 'Modelado relacional, SQL, administración y optimización'),
    ('Literatura Universal', 'Novelas, cuentos y obras maestras universales'),
    ('Ciencias de la Computación', 'Algoritmos, estructuras de datos y teoría computacional'),
    ('Filosofía e Historia', 'Ensayos históricos y corrientes filosóficas');
GO

-- Editoriales
IF NOT EXISTS (SELECT 1 FROM dbo.Editoriales WHERE NombreEditorial = 'Prentice Hall')
    INSERT INTO dbo.Editoriales (NombreEditorial, Pais) VALUES 
    ('Prentice Hall', 'Estados Unidos'),
    ('O''Reilly Media', 'Estados Unidos'),
    ('Editorial Planeta', 'España'),
    ('Penguin Random House', 'Reino Unido'),
    ('Addison-Wesley', 'Estados Unidos');
GO

-- Idiomas
IF NOT EXISTS (SELECT 1 FROM dbo.Idiomas WHERE NombreIdioma = 'Español')
    INSERT INTO dbo.Idiomas (NombreIdioma, CodigoISO) VALUES 
    ('Español', 'es'),
    ('Inglés', 'en'),
    ('Portugués', 'pt');
GO

-- Autores
IF NOT EXISTS (SELECT 1 FROM dbo.Autores WHERE Nombre = 'Robert' AND Apellido = 'Martin')
    INSERT INTO dbo.Autores (Nombre, Apellido, Nacionalidad) VALUES 
    ('Robert', 'Martin', 'Estadounidense'),
    ('Martin', 'Fowler', 'Británico'),
    ('Gabriel', 'García Márquez', 'Colombiano'),
    ('Abraham', 'Silberschatz', 'Estadounidense'),
    ('Erich', 'Gamma', 'Suizo');
GO

-- Libros y Ediciones
IF NOT EXISTS (SELECT 1 FROM dbo.Libros WHERE Titulo = 'Clean Code: A Handbook of Agile Software Craftsmanship')
BEGIN
    DECLARE @CatIng INT = (SELECT IdCategoria FROM dbo.Categorias WHERE NombreCategoria = 'Ingeniería de Software');
    DECLARE @CatBD INT = (SELECT IdCategoria FROM dbo.Categorias WHERE NombreCategoria = 'Bases de Datos');
    DECLARE @CatLit INT = (SELECT IdCategoria FROM dbo.Categorias WHERE NombreCategoria = 'Literatura Universal');

    DECLARE @EditPrentice INT = (SELECT IdEditorial FROM dbo.Editoriales WHERE NombreEditorial = 'Prentice Hall');
    DECLARE @EditAddison INT = (SELECT IdEditorial FROM dbo.Editoriales WHERE NombreEditorial = 'Addison-Wesley');
    DECLARE @EditPlaneta INT = (SELECT IdEditorial FROM dbo.Editoriales WHERE NombreEditorial = 'Editorial Planeta');

    DECLARE @IdEsp INT = (SELECT IdIdioma FROM dbo.Idiomas WHERE CodigoISO = 'es');
    DECLARE @IdIng INT = (SELECT IdIdioma FROM dbo.Idiomas WHERE CodigoISO = 'en');

    DECLARE @AutUncleBob INT = (SELECT IdAutor FROM dbo.Autores WHERE Apellido = 'Martin');
    DECLARE @AutFowler INT = (SELECT IdAutor FROM dbo.Autores WHERE Apellido = 'Fowler');
    DECLARE @AutGabo INT = (SELECT IdAutor FROM dbo.Autores WHERE Apellido = 'García Márquez');

    -- Libro 1
    INSERT INTO dbo.Libros (Titulo, IdCategoria) VALUES ('Clean Code', @CatIng);
    DECLARE @IdL1 INT = SCOPE_IDENTITY();
    INSERT INTO dbo.LibroEdiciones (IdLibro, IdEditorial, IdIdioma, ISBN, NumeroEdicion, AnioPublicacion, Resumen, ResenaEditorial)
    VALUES (@IdL1, @EditPrentice, @IdIng, '978-0132350884', 1, 2008, 'Guía canónica para escribir código legible, mantenible y robusto.', 'Obra esencial para ingenieros de software.');
    DECLARE @IdEd1 INT = SCOPE_IDENTITY();
    INSERT INTO dbo.EdicionAutores (IdEdicion, IdAutor, RolAutor) VALUES (@IdEd1, @AutUncleBob, 'Autor Principal');

    -- Libro 2
    INSERT INTO dbo.Libros (Titulo, IdCategoria) VALUES ('Refactoring: Improving the Design of Existing Code', @CatIng);
    DECLARE @IdL2 INT = SCOPE_IDENTITY();
    INSERT INTO dbo.LibroEdiciones (IdLibro, IdEditorial, IdIdioma, ISBN, NumeroEdicion, AnioPublicacion, Resumen, ResenaEditorial)
    VALUES (@IdL2, @EditAddison, @IdIng, '978-0134757599', 2, 2018, 'Patrones sistemáticos de refactorización para mejorar código legacy.', 'Segunda edición actualizada con ejemplos en JavaScript.');
    DECLARE @IdEd2 INT = SCOPE_IDENTITY();
    INSERT INTO dbo.EdicionAutores (IdEdicion, IdAutor, RolAutor) VALUES (@IdEd2, @AutFowler, 'Autor Principal');

    -- Libro 3
    INSERT INTO dbo.Libros (Titulo, IdCategoria) VALUES ('Cien Años de Soledad', @CatLit);
    DECLARE @IdL3 INT = SCOPE_IDENTITY();
    INSERT INTO dbo.LibroEdiciones (IdLibro, IdEditorial, IdIdioma, ISBN, NumeroEdicion, AnioPublicacion, Resumen, ResenaEditorial)
    VALUES (@IdL3, @EditPlaneta, @IdEsp, '978-8437604947', 50, 2017, 'Historia de la familia Buendía en el pueblo mítico de Macondo.', 'Edición conmemorativa ilustrada.');
    DECLARE @IdEd3 INT = SCOPE_IDENTITY();
    INSERT INTO dbo.EdicionAutores (IdEdicion, IdAutor, RolAutor) VALUES (@IdEd3, @AutGabo, 'Autor Principal');

    -- Ejemplares físicos
    DECLARE @IdEstDisp INT = (SELECT IdEstado FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Disponible');
    DECLARE @IdEstDanado INT = (SELECT IdEstado FROM dbo.Estados WHERE TablaRelacionada = 'Ejemplares' AND NombreEstado = 'Dañado');

    INSERT INTO dbo.Ejemplares (IdEdicion, CodigoEjemplar, UbicacionEstante, IdEstado, ObservacionFisica) VALUES
    (@IdEd1, 'EJ-0001', 'Estante A-1', @IdEstDisp, 'Copia nueva en perfecto estado'),
    (@IdEd1, 'EJ-0002', 'Estante A-1', @IdEstDisp, 'Buen estado general'),
    (@IdEd1, 'EJ-0003', 'Estante A-2', @IdEstDanado, 'Cubierta con ligero desgaste en lomo'),
    (@IdEd2, 'EJ-0004', 'Estante B-1', @IdEstDisp, 'Edición tapa dura impecable'),
    (@IdEd2, 'EJ-0005', 'Estante B-1', @IdEstDisp, 'Buen estado general'),
    (@IdEd3, 'EJ-0006', 'Estante C-3', @IdEstDisp, 'Copia de biblioteca forrada en vinilo'),
    (@IdEd3, 'EJ-0007', 'Estante C-3', @IdEstDisp, 'Copia de colección');
END
GO

-- Clientes iniciales
DECLARE @IdEstClienteHab INT = (SELECT IdEstado FROM dbo.Estados WHERE TablaRelacionada = 'Clientes' AND NombreEstado = 'Habilitado');
DECLARE @IdEstClienteSusp INT = (SELECT IdEstado FROM dbo.Estados WHERE TablaRelacionada = 'Clientes' AND NombreEstado = 'Suspendido');

IF NOT EXISTS (SELECT 1 FROM dbo.Clientes WHERE DNI = '12345678')
BEGIN
    INSERT INTO dbo.Clientes (DNI, NombreCompleto, Telefono, Email, Direccion, IdEstado) VALUES
    ('12345678', 'Carlos Eduardo Mendoza', '987654321', 'carlos.mendoza@email.com', 'Av. Universitaria 1420', @IdEstClienteHab),
    ('87654321', 'Ana María Rodríguez', '912345678', 'ana.rodriguez@email.com', 'Jr. Las Palmeras 450', @IdEstClienteHab),
    ('45678912', 'Jorge Luis Benítez', '998877665', 'jorge.benitez@email.com', 'Calle Los Sauces 120', @IdEstClienteSusp);
END
GO

-- Préstamo de prueba activo
-- Insertamos a través del trigger para validar su correcto funcionamiento
DECLARE @IdCli1 INT = (SELECT TOP 1 IdCliente FROM dbo.Clientes WHERE DNI = '12345678');
DECLARE @IdEj1 INT = (SELECT TOP 1 IdEjemplar FROM dbo.Ejemplares WHERE CodigoEjemplar = 'EJ-0002');
DECLARE @IdUsrAdmin INT = (SELECT TOP 1 IdUsuario FROM dbo.Usuarios WHERE NombreUsuario = 'admin');

IF NOT EXISTS (SELECT 1 FROM dbo.Prestamos WHERE IdCliente = @IdCli1 AND IdEjemplar = @IdEj1)
BEGIN
    INSERT INTO dbo.Prestamos (
        IdCliente,
        IdEjemplar,
        IdUsuarioRegistro,
        FechaPrestamo,
        FechaDevolucionEsperada,
        Observaciones
    )
    VALUES (
        @IdCli1,
        @IdEj1,
        @IdUsrAdmin,
        DATEADD(day, -5, GETDATE()),
        DATEADD(day, 5, GETDATE()),
        'Préstamo académico regular por 10 días'
    );
END
GO
