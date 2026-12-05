# Sistema de Gestión Académica

Aplicación Python para administrar profesores, aprendices, cursos, inscripciones, calificaciones e informes de formación titulada y complementaria. El proyecto conserva la capa de dominio orientada a objetos del aplicativo original, la persiste en **PostgreSQL mediante Django ORM** y expone una **API REST con Django REST Framework** y documentación OpenAPI generada con `drf-spectacular`.

## Integrantes

- Beimar Alejandro Rocha Suarez
- Sergio Andres Losada Lavao

## Requisitos

- Python 3.10 o superior (verificado con 3.13.5).
- PostgreSQL (instalación local o Docker).
- Git.
- Dependencias declaradas en `requirements.txt`: Django 6.1.4, djangorestframework 3.18.3, `psycopg[binary]` >= 3.2, python-dotenv >= 1.0 y drf-spectacular >= 0.28.

La guía detallada de instalación, configuración de PostgreSQL y ejecución está en `documentacion/GUIA_PASO_A_PASO.md`.

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env               # Windows: Copy-Item .env.example .env
# Editar .env con las credenciales reales antes de continuar
python manage.py migrate
python manage.py check
```

`migrate` crea las tablas en la base indicada por `DB_NAME` y aplica las dos migraciones de `academia`: esquema inicial y catálogo de modalidades. El archivo `database/schema.sql` es un esquema físico de referencia en dialecto SQLite; **no** se ejecuta en tiempo de ejecución, ya que la persistencia activa es PostgreSQL.

Ejemplo de creación de la base y el usuario en una instalación local (para Docker, ver la guía paso a paso):

```sql
CREATE DATABASE academica_db;
CREATE USER academica_user WITH PASSWORD 'tu_password_segura';
ALTER ROLE academica_user SET client_encoding TO 'utf8';
ALTER ROLE academica_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE academica_user SET timezone TO 'America/Bogota';
GRANT ALL PRIVILEGES ON DATABASE academica_db TO academica_user;

-- En PostgreSQL 15+, otorgar permisos sobre el esquema public:
\c academica_db
GRANT ALL ON SCHEMA public TO academica_user;
```

### Variables de entorno

`config/settings.py` carga las variables desde `.env` con `python-dotenv`.

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `SECRET_KEY` | Clave secreta de Django | `django-insecure-desarrollo-local-academica` |
| `DEBUG` | Modo depuración (`1`/`0`, `True`/`False`) | `True` |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por comas | `127.0.0.1,localhost` |
| `DB_NAME` | Nombre de la base PostgreSQL | `academica_db` |
| `DB_USER` | Usuario de PostgreSQL | `academica_user` |
| `DB_PASSWORD` | Contraseña de PostgreSQL | `tu_password_segura` |
| `DB_HOST` | Host de PostgreSQL | `localhost` |
| `DB_PORT` | Puerto de PostgreSQL | `5432` |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Solo para el contenedor Docker (`.env` se pasa con `--env-file .env`) | — |

El archivo `.env` está excluido de Git; `.env.example` es la plantilla versionada.

## Ejecución

Consola (persistente):

```bash
./ejecutar.sh
# o: python3 -B main.py
```

API REST:

```bash
python manage.py runserver 0.0.0.0:8000
```

`runserver` es el servidor de desarrollo; para producción se recomienda un servidor WSGI/ASGI con varios workers (`config.wsgi:application` / `config.asgi:application`).

Verificación rápida: `GET http://127.0.0.1:8000/api/health/` responde `{"status":"ok","persistencia":"Django ORM / PostgreSQL"}`.

Documentación interactiva y esquema:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- Esquema OpenAPI: `http://127.0.0.1:8000/api/schema/`
- Admin de Django: `http://127.0.0.1:8000/admin/`

## Arquitectura

```
UI de consola (src/ui/menu.py) ─┐
API REST (academia/views.py) ───┤        Admin de Django
   serializers.py / urls.py     ├─> GestionAcademica (fachada)
                                │        │
                                │        ▼
                                │  Gestores (src/servicios) ─> reglas de negocio
                                │        │
                                │        ▼
                                │  IRepositorio (src/interfaces)
                                │        │
                                │        ▼
                                │  RepositorioDjango (src/repositorios) ─> academia/models.py
                                │                                             │
                                └──────────────────────────────────────────────┴─> PostgreSQL
```

La inversión de dependencias se mantiene: los gestores reciben `IRepositorio` por constructor y desconocen Django. `RepositorioDjango` traduce entre filas ORM y objetos de dominio. `RepositorioMemoria` se conserva como referencia del aplicativo original.

Documentación de diseño y operación:

- `documentacion/mer.md`: análisis del aplicativo, entidades, atributos, relaciones y diagrama ER.
- `documentacion/modelo_relacional.md`: tablas, diccionario de datos, 1FN/2FN/3FN y pruebas.
- `database/schema.sql`: esquema físico de referencia (SQLite).
- `documentacion/GUIA_PASO_A_PASO.md`: instalación, PostgreSQL, API y ejecución paso a paso.
- `documentacion/GUIA_SUBIDA_PAREJA.md`: guía de trabajo colaborativo.

## Endpoints

Base: `/api/`. Cuerpo JSON salvo que se indique lo contrario.

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/health/` | Estado del servicio |
| GET / POST | `/profesores/` | Listar / registrar profesor |
| GET / PUT / DELETE | `/profesores/{documento}/` | Consultar / actualizar / eliminar |
| GET | `/profesores/{documento}/cursos/` | Cursos a cargo del profesor |
| GET / POST | `/aprendices/` | Listar / registrar aprendiz |
| GET / PUT / DELETE | `/aprendices/{documento}/` | Consultar / actualizar / eliminar |
| GET | `/aprendices/{documento}/cursos/` | Cursos inscritos por el aprendiz |
| GET / POST | `/cursos/` | Listar / crear curso |
| GET / PUT / DELETE | `/cursos/{codigo}/` | Consultar / actualizar / eliminar |
| GET | `/cursos/{codigo}/aprendices/` | Aprendices inscritos en el curso |
| POST | `/cursos/{codigo}/profesor/` | Asignar responsable (`codigo_profesor`) |
| GET | `/modalidades/` | Catálogo de modalidades |
| GET / POST | `/inscripciones/` | Listar / inscribir |
| GET / PATCH / DELETE | `/inscripciones/{documento}/{codigo}/` | Consultar / cambiar estado / eliminar |
| GET | `/calificaciones/?documento=&curso=` | Consultar notas (parámetros obligatorios) |
| POST / PUT / DELETE | `/calificaciones/` | Registrar / modificar nota / eliminar |
| GET | `/rendimiento/?documento=&curso=` | Promedio, aprobación y notas |
| GET | `/informes/aprendiz/?documento=` | Informe por aprendiz |
| GET | `/informes/curso/?codigo=` | Informe por curso |
| GET | `/informes/general/` | Informe general |

Ejemplos de cuerpo:

```json
POST /api/profesores/
{"nombre":"Ana Pérez","documento":"1001","edad":35,"profesion":"Ingeniera","codigo":"P01","especialidad":"Python"}

POST /api/cursos/
{"codigo":"C01","nombre":"Python Básico","descripcion":"Curso introductorio","duracion_horas":40,"modalidad":"titulada"}

POST /api/inscripciones/
{"documento_aprendiz":"2001","codigo_curso":"C01"}

POST /api/calificaciones/
{"documento_aprendiz":"2001","codigo_curso":"C01","notas":[4.0,3.5,5.0]}

PATCH /api/inscripciones/2001/C01/
{"estado":"completado"}

PUT /api/calificaciones/
{"documento_aprendiz":"2001","codigo_curso":"C01","numero_nota":2,"nueva_nota":4.5}

DELETE /api/calificaciones/?documento_aprendiz=2001&codigo_curso=C01
```

Códigos de respuesta: `200` consulta/actualización, `201` creación, `204` eliminación, `400` validación, `404` no encontrado, `409` conflicto de unicidad.

## Reglas de negocio

| Regla | Valor |
| --- | --- |
| Edad permitida | Entero entre 0 y 120 |
| Duración de un curso | Entero mayor que cero |
| Nota permitida | Entre 0.0 y 5.0 |
| Notas mínimas por inscripción | 3 |
| Nota mínima de aprobación | 3.0 |
| Promedio | Dos decimales |
| Estados de inscripción | `activo`, `retirado`, `completado` |
| Unicidad | Documento, código de profesor, código de curso y par aprendiz-curso |

Las reglas se validan en el dominio y se refuerzan con `CHECK`/`UNIQUE` en la base de datos.

## Pruebas

```bash
python manage.py test academia -v 2
```

Resultado observado: **13/13 pruebas OK** (7 de persistencia/integridad y 6 de API). Cubren inserción, consulta, actualización y eliminación; cascadas y restricciones; relación muchos a muchos; reglas de negocio; y respuestas HTTP 200/201/204/400/404/409. Django crea una base de datos de prueba (`test_<DB_NAME>`), por lo que el usuario configurado debe tener permisos para crear bases.

Evidencia de funcionamiento observada en una instancia de prueba poblada:

```text
GET  /api/health/                                              -> 200 {"status":"ok","persistencia":"Django ORM / PostgreSQL"}
GET  /api/rendimiento/?documento=A-DOC-00001&curso=C0001       -> 200 {"promedio":3.1,"aprobado":true,"notas":[3.0,3.1,3.2],"resumen":"Promedio: 3.10 | APROBADO"}
POST /api/profesores/ (documento 1001 repetido)                -> 409 {"error":"Ya existe un profesor con ese código."}
```

Prueba rápida desde Python (con `.env` configurado):

```bash
.venv/bin/python -B -c "
from src.fabrica import construir_sistema
g = construir_sistema()
g.registrar_profesor('Ana Pérez', '3001', 35, 'Ingeniera', 'P03', 'Python')
g.registrar_aprendiz('Juan Gómez', '3002', 20, '3001234567', 'juan@correo.com', 'Calle 1')
g.registrar_curso('C03', 'Python Básico', 'Curso introductorio', 40, 'titulada')
g.asignar_profesor_a_curso('C03', 'P03')
g.inscribir_aprendiz('3002', 'C03')
g.registrar_calificaciones('3002', 'C03', [4.0, 3.5, 5.0])
print(g.consultar_rendimiento('3002', 'C03'))
"
```

Salida esperada: `Promedio: 4.17 | APROBADO`.

## Programación orientada a objetos y SOLID

| Pilar / principio | Aplicación |
| --- | --- |
| Encapsulamiento | Atributos privados con getters y setters validados en `src/modelos/` |
| Abstracción | `Persona`, `Modalidad` e `IRepositorio` como clases abstractas |
| Herencia | `Profesor`/`Aprendiz` de `Persona`; modalidades de `Modalidad` |
| Polimorfismo | `mostrar_informacion()` y `obtener_rol()` con comportamiento propio por subtipo |
| SRP | Modelos, gestores, repositorio, fachada y vistas con una responsabilidad cada uno |
| OCP | Nuevas modalidades se agregan como subclases sin tocar `Curso` |
| LSP | `Profesor` y `Aprendiz` sustituyen a `Persona` |
| ISP | `IRegistrable`, `IListable`, `IBuscablePor*`, `IRepositorio` |
| DIP | Gestores dependen de `IRepositorio`; `GestionAcademica` recibe colaboradores por constructor |

## Control de versiones

Rama activa: `develop`. Rama principal: `main`. El remoto `origin` apunta a `https://github.com/sergioandreslosadalavao-oss/sistema-gestion-academica.git`.

Hitos del historial local:

- `24bb5ff` — persistencia del dominio con Django ORM y migraciones.
- `7fa56df` — API REST con Django REST Framework.
- `73b2d03` — configuración de PostgreSQL, documentación paso a paso y drf-spectacular.
- `34ff302` — actualización del MER.

Las funcionalidades se integraron mediante merges desde ramas `feature/*`. Publicar (push), crear pull requests y fusionar quedan como decisiones humanas.

## Limitaciones conocidas

- La API no implementa autenticación ni autorización: `REST_FRAMEWORK` usa `AllowAny` y no define clases de autenticación. Está pensada para uso local o de desarrollo.
- El valor por defecto de `SECRET_KEY` es solo de desarrollo; en despliegue se debe proveer `SECRET_KEY`.
- Algunas búsquedas del dominio se resuelven recorriendo todas las filas en memoria (`GestorCalificaciones.buscar_por_inscripcion` y `GestorInscripciones.buscar`) y los listados no están paginados. Con volúmenes grandes degradan la latencia de `/rendimiento/`, `/inscripciones/` e `/informes/general/`; se recomienda filtrar en la base de datos y paginar.
- Escrituras concurrentes con valores únicos repetidos pueden terminar en un error 500 si la restricción `UNIQUE` se vulnera después de la validación; conviene manejar `IntegrityError` como conflicto 409.
