CREATE TABLE plazos (
    prioridad text PRIMARY KEY,
    respuesta integer NOT NULL CHECK (respuesta > 0),
    resolucion integer NOT NULL CHECK (resolucion >= respuesta)
);
INSERT INTO plazos VALUES ('baja',24,72), ('media',8,48), ('alta',4,24), ('urgente',1,4);

ALTER TABLE tickets ADD COLUMN vence_respuesta timestamptz,
                    ADD COLUMN vence_resolucion timestamptz;

CREATE FUNCTION calcular_plazos() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    SELECT NEW.creado + make_interval(hours => p.respuesta),
           NEW.creado + make_interval(hours => p.resolucion)
    INTO STRICT NEW.vence_respuesta, NEW.vence_resolucion
    FROM plazos p WHERE p.prioridad = NEW.prioridad;
    RETURN NEW;
END;
$$;

CREATE TRIGGER fijar_plazos BEFORE INSERT OR UPDATE OF creado ON tickets
FOR EACH ROW EXECUTE FUNCTION calcular_plazos();

UPDATE tickets SET creado = creado;
ALTER TABLE tickets ALTER COLUMN vence_respuesta SET NOT NULL,
                    ALTER COLUMN vence_resolucion SET NOT NULL;
