ALTER TABLE tickets ADD COLUMN respuestas jsonb NOT NULL DEFAULT '[]',
                    ADD COLUMN primera_respuesta timestamptz;
