ALTER TABLE tickets ADD COLUMN cerrado timestamptz,
                    ALTER COLUMN nombre DROP NOT NULL,
                    ALTER COLUMN contacto DROP NOT NULL,
                    ADD CHECK ((estado = 'cerrado') = (cerrado IS NOT NULL)),
                    ADD CHECK (estado = 'abierto' OR (nombre IS NULL AND contacto IS NULL));
