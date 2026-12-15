CREATE TABLE tickets (
    orden bigint GENERATED ALWAYS AS IDENTITY,
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    cliente text NOT NULL,
    nombre text NOT NULL,
    contacto text NOT NULL,
    categoria text NOT NULL,
    prioridad text NOT NULL CHECK (prioridad IN ('baja','media','alta','urgente')),
    descripcion text NOT NULL,
    estado text NOT NULL DEFAULT 'abierto' CHECK (estado IN ('abierto','cerrado')),
    nivel smallint NOT NULL DEFAULT 1 CHECK (nivel BETWEEN 1 AND 3),
    asignado text,
    creado timestamptz NOT NULL DEFAULT now()
);
