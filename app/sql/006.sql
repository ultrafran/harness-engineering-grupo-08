ALTER TABLE tickets ADD COLUMN respuesta_vencida boolean NOT NULL DEFAULT false,
                    ADD COLUMN resolucion_vencida boolean NOT NULL DEFAULT false;

UPDATE tickets SET respuesta_vencida = primera_respuesta IS NULL OR primera_respuesta > vence_respuesta,
                   resolucion_vencida = cerrado > vence_resolucion
WHERE cerrado IS NOT NULL;
