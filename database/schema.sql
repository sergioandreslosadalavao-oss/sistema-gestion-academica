-- Esquema relacional del sistema de gestión académica (SQLite 3).
-- Cada conexión debe ejecutar: PRAGMA foreign_keys = ON;

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS persona (
    id_persona INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo       TEXT    NOT NULL CHECK (tipo IN ('profesor', 'aprendiz')),
    nombre     TEXT    NOT NULL CHECK (length(trim(nombre)) > 0),
    documento  TEXT    NOT NULL UNIQUE CHECK (length(trim(documento)) > 0),
    edad       INTEGER NOT NULL CHECK (edad BETWEEN 0 AND 120)
);

CREATE TABLE IF NOT EXISTS profesor (
    id_profesor  INTEGER PRIMARY KEY REFERENCES persona(id_persona) ON DELETE CASCADE,
    codigo       TEXT NOT NULL UNIQUE CHECK (length(trim(codigo)) > 0),
    profesion    TEXT NOT NULL CHECK (length(trim(profesion)) > 0),
    especialidad TEXT NOT NULL CHECK (length(trim(especialidad)) > 0)
);

CREATE TABLE IF NOT EXISTS aprendiz (
    id_aprendiz INTEGER PRIMARY KEY REFERENCES persona(id_persona) ON DELETE CASCADE,
    telefono    TEXT NOT NULL CHECK (length(trim(telefono)) > 0),
    email       TEXT NOT NULL CHECK (length(trim(email)) > 0),
    direccion   TEXT NOT NULL CHECK (length(trim(direccion)) > 0)
);

CREATE TABLE IF NOT EXISTS modalidad (
    id_modalidad INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL UNIQUE CHECK (nombre IN ('titulada', 'complementaria')),
    reglas       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS curso (
    id_curso        INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo          TEXT    NOT NULL UNIQUE CHECK (length(trim(codigo)) > 0),
    nombre          TEXT    NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion     TEXT    NOT NULL CHECK (length(trim(descripcion)) > 0),
    duracion_horas  INTEGER NOT NULL CHECK (duracion_horas > 0),
    id_modalidad    INTEGER NOT NULL REFERENCES modalidad(id_modalidad) ON DELETE RESTRICT,
    id_profesor     INTEGER REFERENCES profesor(id_profesor) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS inscripcion (
    id_inscripcion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_aprendiz    INTEGER NOT NULL REFERENCES aprendiz(id_aprendiz) ON DELETE CASCADE,
    id_curso       INTEGER NOT NULL REFERENCES curso(id_curso) ON DELETE CASCADE,
    fecha          TEXT    NOT NULL CHECK (fecha LIKE '____-__-__'),
    estado         TEXT    NOT NULL DEFAULT 'activo'
                   CHECK (estado IN ('activo', 'retirado', 'completado')),
    CONSTRAINT uq_inscripcion UNIQUE (id_aprendiz, id_curso)
);

CREATE TABLE IF NOT EXISTS calificacion (
    id_calificacion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_inscripcion  INTEGER NOT NULL UNIQUE
                    REFERENCES inscripcion(id_inscripcion) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS nota (
    id_nota         INTEGER PRIMARY KEY AUTOINCREMENT,
    id_calificacion INTEGER NOT NULL REFERENCES calificacion(id_calificacion) ON DELETE CASCADE,
    numero          INTEGER NOT NULL CHECK (numero > 0),
    valor           REAL    NOT NULL CHECK (valor BETWEEN 0.0 AND 5.0),
    CONSTRAINT uq_nota UNIQUE (id_calificacion, numero)
);

CREATE INDEX IF NOT EXISTS idx_curso_modalidad     ON curso(id_modalidad);
CREATE INDEX IF NOT EXISTS idx_curso_profesor      ON curso(id_profesor);
CREATE INDEX IF NOT EXISTS idx_inscripcion_aprendiz ON inscripcion(id_aprendiz);
CREATE INDEX IF NOT EXISTS idx_inscripcion_curso   ON inscripcion(id_curso);
CREATE INDEX IF NOT EXISTS idx_nota_calificacion   ON nota(id_calificacion);

INSERT OR IGNORE INTO modalidad (nombre, reglas) VALUES
    ('titulada', 'Formación titulada: período largo y culmina con un título.'),
    ('complementaria', 'Formación complementaria: duración corta y enfocada en una habilidad.');
