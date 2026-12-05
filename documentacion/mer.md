# Modelo Entidad-Relación (MER)

## 1. Análisis del aplicativo existente

El aplicativo original es una aplicación de consola-python sin base de datos. La información se conserva mientras el proceso está abierto: `RepositorioMemoria` guarda objetos en una lista (`self.__elementos`) y `main.py` crea una instancia distinta por cada agregado. Al cerrar el programa, los datos se pierden.

| Aspecto | Situación encontrada |
| --- | --- |
| Clases | `Persona`, `Profesor`, `Aprendiz`, `Modalidad`, `FormacionTitulada`, `FormacionComplementaria`, `Curso`, `Inscripcion`, `Calificacion`, `GestionAcademica`, gestores, `GeneradorInformes`, `Menu`, `IRepositorio`, `RepositorioMemoria` |
| Atributos | `nombre`, `documento`, `edad`, `profesion`, `codigo`, `especialidad`, `contacto` (teléfono/email/dirección), `duracion_horas`, `modalidad`, `fecha`, `estado`, `notas` |
| Responsabilidades | Los modelos validan y exponen su estado; los gestores aplican reglas de unicidad y coordinan el repositorio; `GestionAcademica` fachada; `Menu` interactúa con la persona |
| Relaciones | `Profesor` y `Aprendiz` heredan de `Persona`; `Curso` referencia a un `Profesor`; `Inscripcion` referencia a un `Aprendiz` y un `Curso`; `Calificacion` referencia a una `Inscripcion` |
| Almacenamiento | Listas en memoria, una por repositorio. Sin claves, sin índices, sin integridad referencial gestionada por el gestor de datos |
| Operaciones de usuario | Registrar, consultar, listar y buscar profesores y aprendices; crear cursos y asignar responsable; inscribir aprendices y consultar inscripciones; registrar/modificar/consultar notas; generar informes |

### Limitaciones confirmadas

- Los datos desaparecen al cerrar la aplicación.
- No hay base de datos que conserve información histórica.
- Las relaciones se mantienen por referencias de objetos, sin restricciones del lado del almacenamiento.
- La lógica está acoplada a la ejecución de un programa de consola.

## 2. Entidades y atributos

`UK` = clave única; `PK` = clave primaria; `FK` = clave foránea.

### Persona (supertipo)

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_persona | Identificador del individuo | INTEGER | — | No | Autoincremental | PK |
| tipo | Discriminador de especialización | TEXT | 9 | No | `profesor` o `aprendiz` | — |
| nombre | Nombre completo | TEXT | 150 | No | No vacío | — |
| documento | Documento de identidad | TEXT | 30 | No | No vacío, único | UK |
| edad | Edad en años | INTEGER | — | No | Entero 0..120 | — |

### Profesor (subtipo de Persona)

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_profesor | Id de la persona especializada | INTEGER | — | No | Hereda de persona | PK, FK |
| codigo | Código interno del profesor | TEXT | 20 | No | No vacío, único | UK |
| profesion | Profesión declarada | TEXT | 100 | No | No vacío | — |
| especialidad | Área de especialización | TEXT | 100 | No | No vacío | — |

### Aprendiz (subtipo de Persona)

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_aprendiz | Id de la persona especializada | INTEGER | — | No | Hereda de persona | PK, FK |
| telefono | Teléfono de contacto | TEXT | 30 | No | No vacío | — |
| email | Correo electrónico | TEXT | 120 | No | No vacío | — |
| direccion | Dirección postal | TEXT | 200 | No | No vacío | — |

### Modalidad

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_modalidad | Identificador de la modalidad | INTEGER | — | No | Autoincremental | PK |
| nombre | Nombre de la modalidad | TEXT | 20 | No | `titulada` o `complementaria`, único | UK |
| reglas | Descripción de las reglas | TEXT | 250 | No | No vacío | — |

### Curso

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_curso | Identificador del curso | INTEGER | — | No | Autoincremental | PK |
| codigo | Código del curso | TEXT | 20 | No | No vacío, único | UK |
| nombre | Nombre del curso | TEXT | 150 | No | No vacío | — |
| descripcion | Descripción del curso | TEXT | 500 | No | No vacío | — |
| duracion_horas | Duración en horas | INTEGER | — | No | Entero > 0 | — |
| id_modalidad | Modalidad del curso | INTEGER | — | No | Existente en modalidad | FK |
| id_profesor | Profesor responsable | INTEGER | — | Sí | Existente en profesor; null = sin asignar | FK |

### Inscripcion (entidad asociativa N:M)

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_inscripcion | Identificador de la inscripción | INTEGER | — | No | Autoincremental | PK |
| id_aprendiz | Aprendiz inscrito | INTEGER | — | No | Existente en aprendiz | FK |
| id_curso | Curso elegido | INTEGER | — | No | Existente en curso | FK |
| fecha | Fecha de inscripción | TEXT (ISO `AAAA-MM-DD`) | 10 | No | Formato de fecha | — |
| estado | Estado de la inscripción | TEXT | 12 | No | `activo`, `retirado`, `completado`; por defecto `activo` | — |

Restricción de unicidad: `(id_aprendiz, id_curso)`. Impide inscribir dos veces al mismo aprendiz en el mismo curso.

### Calificacion

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_calificacion | Identificador de la calificación | INTEGER | — | No | Autoincremental | PK |
| id_inscripcion | Inscripción evaluada | INTEGER | — | No | Existente, única | FK, UK |

### Nota (entidad adicional justificada)

El aplicativo guarda `Calificacion.__notas` como una lista. En el modelo relacional esa lista se descompone en filas para cumplir 1FN; permite además modificar una nota individual sin reescribir la colección completa.

| Atributo | Descripción | Tipo | Tamaño | Nulo | Restricción | Clave |
| --- | --- | --- | --- | --- | --- | --- |
| id_nota | Identificador de la nota | INTEGER | — | No | Autoincremental | PK |
| id_calificacion | Calificación a la que pertenece | INTEGER | — | No | Existente en calificación | FK |
| numero | Posición de la nota (1..N) | INTEGER | — | No | Entero > 0 | — |
| valor | Valor numérico de la nota | REAL | — | No | 0.0..5.0 | — |

Restricción de unicidad: `(id_calificacion, numero)`.

## 3. Relaciones y cardinalidades

| Relación | Cardinalidad | Implementación |
| --- | --- | --- |
| Persona → Profesor | 1:1 | `profesor.id_profesor` es PK y FK a `persona.id_persona` |
| Persona → Aprendiz | 1:1 | `aprendiz.id_aprendiz` es PK y FK a `persona.id_persona` |
| Modalidad → Curso | 1:N | `curso.id_modalidad` FK NOT NULL |
| Profesor → Curso | 1:N (0..N) | `curso.id_profesor` FK NULL; un curso tiene a lo sumo un responsable |
| Aprendiz ↔ Curso | N:M | Resuelta por `inscripcion`, con `(id_aprendiz, id_curso)` único |
| Inscripción → Calificación | 1:1 (0..1) | `calificacion.id_inscripcion` FK UNIQUE |
| Calificación → Nota | 1:N (mínimo 3 en la regla de negocio) | `nota.id_calificacion` FK; `(id_calificacion, numero)` único |

```mermaid
erDiagram
    PERSONA ||--o| PROFESOR : "especializa"
    PERSONA ||--o| APRENDIZ : "especializa"
    MODALIDAD ||--o{ CURSO : "clasifica"
    PROFESOR ||--o{ CURSO : "responsable de"
    APRENDIZ ||--o{ INSCRIPCION : "se inscribe"
    CURSO ||--o{ INSCRIPCION : "recibe"
    INSCRIPCION ||--o| CALIFICACION : "evalua"
    CALIFICACION ||--|{ NOTA : "contiene"

    PERSONA {
        int id_persona PK
        string tipo
        string nombre
        string documento UK
        int edad
    }
    PROFESOR {
        int id_profesor PK_FK
        string codigo UK
        string profesion
        string especialidad
    }
    APRENDIZ {
        int id_aprendiz PK_FK
        string telefono
        string email
        string direccion
    }
    MODALIDAD {
        int id_modalidad PK
        string nombre UK
        string reglas
    }
    CURSO {
        int id_curso PK
        string codigo UK
        string nombre
        string descripcion
        int duracion_horas
        int id_modalidad FK
        int id_profesor FK
    }
    INSCRIPCION {
        int id_inscripcion PK
        int id_aprendiz FK
        int id_curso FK
        string fecha
        string estado
    }
    CALIFICACION {
        int id_calificacion PK
        int id_inscripcion FK_UK
    }
    NOTA {
        int id_nota PK
        int id_calificacion FK
        int numero
        real valor
    }
```

## 4. Reglas de negocio conservadas

| Regla | Valor | Dónde se garantiza |
| --- | --- | --- |
| Edad permitida | Entero 0..120 | Modelo + `CHECK` en `persona` |
| Duración de un curso | Entero > 0 | Modelo + `CHECK` en `curso` |
| Nota permitida | 0.0..5.0 | Modelo + `CHECK` en `nota` |
| Notas mínimas por inscripción | 3 | `Calificacion.validar_cantidad_notas()` y capa API |
| Nota mínima de aprobación | 3.0 | `Calificacion.esta_aprobado()` |
| Promedio | Dos decimales | `Calificacion.calcular_promedio()` |
| Estados de inscripción | `activo`, `retirado`, `completado` | Modelo + `CHECK` en `inscripcion` |
| Unicidad de documento, código de profesor y código de curso | Únicos | `UNIQUE` + validación en gestores |
| Un aprendiz no se inscribe dos veces al mismo curso | Único | `UNIQUE(id_aprendiz, id_curso)` + validación en gestor |

## 5. Decisiones de diseño

1. **Gestor: SQLite.** No requiere servidor, está en la biblioteca estándar de Python y permite una migración progresiva sin infraestructura adicional. Tradeoff: para varios clientes escribiendo en paralelo en producción conviene PostgreSQL; el diseño usa sentencias SQL estándar y claves foráneas declaradas, por lo que el cambio de gestor no afecta el modelo.
2. **Persona con tablas de especialización.** `persona` conserva los atributos comunes y `profesor`/`aprendiz` guardan solo los atributos propios. Evita columnas nulas innecesarias y mantiene la jerarquía de clases del código original.
3. **Modalidad como catálogo.** Las clases `FormacionTitulada` y `FormacionComplementaria` se conservan en la capa de dominio; en la base de datos se persiste solo `id_modalidad`, sembrada con los dos valores existentes.
4. **Nota como entidad.** Resuelve 1FN y permite `PUT` de una sola nota sin reemplazar la lista completa.
5. **Integridad en la base de datos.** `PRAGMA foreign_keys = ON` se activa en cada conexión; las restricciones `UNIQUE` y `CHECK` complementan las validaciones de dominio.
