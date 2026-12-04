# Modelo relacional, diccionario de datos y normalización

## 1. Esquema relacional

Notación: `PK` clave primaria, `FK` clave foránea, `UK` clave única, `NN` NOT NULL.

```
persona(
    id_persona INTEGER PK AUTOINCREMENT,
    tipo TEXT NN UK? no — CHECK ('profesor','aprendiz'),
    nombre TEXT NN,
    documento TEXT NN UK,
    edad INTEGER NN CHECK (0..120)
)

profesor(
    id_profesor INTEGER PK FK -> persona.id_persona ON DELETE CASCADE,
    codigo TEXT NN UK,
    profesion TEXT NN,
    especialidad TEXT NN
)

aprendiz(
    id_aprendiz INTEGER PK FK -> persona.id_persona ON DELETE CASCADE,
    telefono TEXT NN,
    email TEXT NN,
    direccion TEXT NN
)

modalidad(
    id_modalidad INTEGER PK AUTOINCREMENT,
    nombre TEXT NN UK CHECK ('titulada','complementaria'),
    reglas TEXT NN
)

curso(
    id_curso INTEGER PK AUTOINCREMENT,
    codigo TEXT NN UK,
    nombre TEXT NN,
    descripcion TEXT NN,
    duracion_horas INTEGER NN CHECK (> 0),
    id_modalidad INTEGER NN FK -> modalidad.id_modalidad ON DELETE RESTRICT,
    id_profesor INTEGER FK -> profesor.id_profesor ON DELETE SET NULL
)

inscripcion(
    id_inscripcion INTEGER PK AUTOINCREMENT,
    id_aprendiz INTEGER NN FK -> aprendiz.id_aprendiz ON DELETE CASCADE,
    id_curso INTEGER NN FK -> curso.id_curso ON DELETE CASCADE,
    fecha TEXT NN CHECK (formato AAAA-MM-DD),
    estado TEXT NN DEFAULT 'activo' CHECK ('activo','retirado','completado'),
    UNIQUE (id_aprendiz, id_curso)
)

calificacion(
    id_calificacion INTEGER PK AUTOINCREMENT,
    id_inscripcion INTEGER NN UK FK -> inscripcion.id_inscripcion ON DELETE CASCADE
)

nota(
    id_nota INTEGER PK AUTOINCREMENT,
    id_calificacion INTEGER NN FK -> calificacion.id_calificacion ON DELETE CASCADE,
    numero INTEGER NN CHECK (> 0),
    valor REAL NN CHECK (0.0..5.0),
    UNIQUE (id_calificacion, numero)
)
```

El script ejecutable está en `database/schema.sql`.

## 2. Diccionario de datos

| Tabla | Columna | Tipo | Nulo | PK/FK/UK | Descripción |
| --- | --- | --- | --- | --- | --- |
| persona | id_persona | INTEGER | No | PK | Identificador de la persona |
| persona | tipo | TEXT | No | — | Discriminador: `profesor` o `aprendiz` |
| persona | nombre | TEXT | No | — | Nombre completo |
| persona | documento | TEXT | No | UK | Documento de identidad |
| persona | edad | INTEGER | No | — | Edad en años (0..120) |
| profesor | id_profesor | INTEGER | No | PK, FK | Id de la persona especializada |
| profesor | codigo | TEXT | No | UK | Código interno del profesor |
| profesor | profesion | TEXT | No | — | Profesión |
| profesor | especialidad | TEXT | No | — | Especialidad |
| aprendiz | id_aprendiz | INTEGER | No | PK, FK | Id de la persona especializada |
| aprendiz | telefono | TEXT | No | — | Teléfono |
| aprendiz | email | TEXT | No | — | Correo electrónico |
| aprendiz | direccion | TEXT | No | — | Dirección |
| modalidad | id_modalidad | INTEGER | No | PK | Identificador de modalidad |
| modalidad | nombre | TEXT | No | UK | `titulada` o `complementaria` |
| modalidad | reglas | TEXT | No | — | Reglas descriptivas |
| curso | id_curso | INTEGER | No | PK | Identificador del curso |
| curso | codigo | TEXT | No | UK | Código del curso |
| curso | nombre | TEXT | No | — | Nombre del curso |
| curso | descripcion | TEXT | No | — | Descripción |
| curso | duracion_horas | INTEGER | No | — | Horas (> 0) |
| curso | id_modalidad | INTEGER | No | FK | Modalidad asociada |
| curso | id_profesor | INTEGER | Sí | FK | Responsable; null = sin asignar |
| inscripcion | id_inscripcion | INTEGER | No | PK | Identificador de la inscripción |
| inscripcion | id_aprendiz | INTEGER | No | FK | Aprendiz inscrito |
| inscripcion | id_curso | INTEGER | No | FK | Curso elegido |
| inscripcion | fecha | TEXT | No | — | Fecha ISO `AAAA-MM-DD` |
| inscripcion | estado | TEXT | No | — | `activo`, `retirado` o `completado` |
| calificacion | id_calificacion | INTEGER | No | PK | Identificador de la calificación |
| calificacion | id_inscripcion | INTEGER | No | FK, UK | Inscripción evaluada |
| nota | id_nota | INTEGER | No | PK | Identificador de la nota |
| nota | id_calificacion | INTEGER | No | FK | Calificación propietaria |
| nota | numero | INTEGER | No | — | Posición 1..N dentro de la calificación |
| nota | valor | REAL | No | — | Valor 0.0..5.0 |

## 3. Normalización aplicada

### Primera forma normal (1FN)

Todas las columnas son atómicas y no hay grupos repetitivos. Dos puntos del aplicativo original requirieron descomposición:

- `Aprendiz.contacto` era un diccionario `{telefono, email, direccion}` → tres columnas en `aprendiz`.
- `Calificacion.notas` era una lista → tabla `nota` con una fila por nota y `numero` para conservar el orden.

La fecha de inscripción se guarda como texto ISO `AAAA-MM-DD`, que es atómico y comparable léxicamente en SQLite.

### Segunda forma normal (2FN)

La tabla `inscripcion` tiene clave primaria simple (`id_inscripcion`), por lo que no hay dependencias parciales. Se descartó usar `(id_aprendiz, id_curso)` como PK compuesta porque:
- la fecha y el estado dependen de la combinación completa, y
- el identificador simple simplifica las claves foráneas de `calificacion` y los endpoints.

La unicidad del par se conserva con `UNIQUE (id_aprendiz, id_curso)`. En `nota` ocurre lo mismo: PK simple `id_nota` y `UNIQUE(id_calificacion, numero)`.

### Tercera forma normal (3FN)

No hay dependencias transitivas entre atributos no clave:

- `curso.duracion_horas`, `curso.descripcion` y `curso.nombre` dependen solo de `id_curso`, no de `id_profesor` ni de `id_modalidad`.
- `modalidad.reglas` depende de `id_modalidad`, no de `curso.id_curso`; por eso `reglas` se movió a su propia tabla en lugar de repetirse en cada curso.
- Los datos del profesor dependen de `id_profesor` y no se copian en `curso`; el curso guarda solo la clave foránea.
- `persona` guarda los atributos comunes; `profesion`/`especialidad` y `telefono`/`email`/`direccion` viven en tablas especializadas, evitando nulos y repetición.

### Anomalías evitadas

| Anomalía | Mecanismo |
| --- | --- |
| Inserción | `UNIQUE` en documento/código impide registros duplicados; `CHECK` impide edades, duraciones y notas inválidas |
| Actualización | No hay datos redundantes: cambiar el nombre de un profesor no obliga a actualizar cursos |
| Eliminación | `ON DELETE CASCADE` borra especializaciones, inscripciones, calificaciones y notas huérfanas; `ON DELETE SET NULL` deja el curso sin responsable al borrar un profesor; `ON DELETE RESTRICT` protege la modalidad catalogada |

## 4. Pruebas de inserción, consulta, actualización y eliminación

Las pruebas automatizadas en `academia/tests/test_repositorio.py` (Django `TestCase`) y `academia/tests/test_api.py` (DRF `APIClient`) cubren:

- **Inserción:** alta de persona, profesor, aprendiz, modalidad (sembrada), curso, inscripción, calificación y tres notas.
- **Consulta:** `buscar` por documento/código, `listar`, consultas con `JOIN` para reconstruir el grafo de objetos.
- **Actualización:** modificar nota y estado de inscripción, verificar persistencia al reabrir la conexión.
- **Eliminación:** borrado de notas, calificación, inscripción y profesor, comprobando los efectos `CASCADE`/`SET NULL`.
- **Integridad:** violación de `UNIQUE`, de `CHECK` y de `FK` produce `sqlite3.IntegrityError`.
