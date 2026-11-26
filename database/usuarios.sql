USE ObservatoriosDb;
GO
IF OBJECT_ID('dbo.Usuarios', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Usuarios (
        Id INT IDENTITY(1,1) PRIMARY KEY,
        Correo NVARCHAR(150) NOT NULL UNIQUE,
        ClaveHash NVARCHAR(100) NOT NULL,
        Rol NVARCHAR(30) NOT NULL DEFAULT 'Visitante'
            CHECK (Rol IN ('Visitante', 'Coordinador'))
    );
END;
GO
-- Cuentas SOLO para la demostración local. Clave de ambas: Visita123!
-- Hash generado con BCrypt.Net-Next. No es la clave de firma del JWT.
IF NOT EXISTS (SELECT 1 FROM dbo.Usuarios WHERE Correo = 'visitante@observatorios.test')
    INSERT INTO dbo.Usuarios (Correo, ClaveHash, Rol) VALUES
    ('visitante@observatorios.test', '$2a$11$UqMmb8pRaEdZ8yliO.Z5tO9oxVvHj393PxUCdLlwbC2r2/qEEx02O', 'Visitante');
IF NOT EXISTS (SELECT 1 FROM dbo.Usuarios WHERE Correo = 'coordinador@observatorios.test')
    INSERT INTO dbo.Usuarios (Correo, ClaveHash, Rol) VALUES
    ('coordinador@observatorios.test', '$2a$11$UqMmb8pRaEdZ8yliO.Z5tO9oxVvHj393PxUCdLlwbC2r2/qEEx02O', 'Coordinador');
GO
-- Para promover otra cuenta registrada por la API, ejecutar desde SQL Server:
-- UPDATE dbo.Usuarios SET Rol = 'Coordinador' WHERE Correo = 'correo@ejemplo.com';
