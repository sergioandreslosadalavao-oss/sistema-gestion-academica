# Sistema de Gestión Académica

Aplicación Python para administrar profesores, aprendices, cursos, inscripciones, calificaciones e informes de formación titulada y complementaria. El proyecto conserva la capa de dominio orientada a objetos del aplicativo original y la migrationa desde persistencia en memoria a **SQLite mediante Django ORM**, exponiendo además una **API REST con Django REST Framework**.

## Integrantes

- Beimar Alejandro Rocha Suarez
- Sergio Andres Losada Lavao

## Requisitos

- Python 3.10 o superior (verificado con 3.13.5).
- Git.
- Dependencias: Django 6.1.4 y djangorestframework 3.18.3 (`requirements.txt`).

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py check
```

`migrate` crea `datos/academica.db` y aplica las dos migraciones de `academia`: esquema y catálogo de modalidades. El archivo de base de datos está ignorado por Git; el esquema versionado vive en `academia/migrations/` y su diseño en `database/schema.sql`.

Variables de entorno opcionales: `ACADEMICA_SECRET_KEY`, `ACADEMICA_DEBUG` (`1`/`0`) y `ACADEMICA_ALLOWED_HOSTS` (lista separada por comas).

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

Verificación rápida: `GET http://127.0.0.1:8000/api/health/` responde `{"status":"ok","persistencia":"Django ORM / SQLite"}`.

## Arquitectura

```
UI de consola (src/ui/menu.py) ─┐
                                ├─> GestionAcademica (fachada)
API REST (academia/views.py) ───┘        │
   serializers.py / urls.py              │
                                         ▼
                    Gestores (src/servicios) ─> reglas de negocio
                                         │
                                         ▼
                       IRepositorio (src/interfaces)
                                         │
                                         ▼
                 RepositorioDjango (src/repositorios) ─> academia/models.py
                                                            │
                                                            ▼
                                                      SQLite
```

La inversión de dependencias se mantiene: los gestores reciben `IRepositorio` por constructor y desconocen Django. `RepositorioDjango` traduce entre filas ORM y objetos de dominio. `RepositorioMemoria` se conserva como referencia del aplicativo original.

Documentación de diseño:

- `documentacion/mer.md`: análisis del aplicativo, entidades, atributos, relaciones y diagrama ER.
- `documentacion/modelo_relacional.md`: tablas, diccionario de datos, 1FN/2FN/3FN y pruebas.
- `database/schema.sql`: esquema físico de referencia (SQLite).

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
| GET / POST / PUT / DELETE | `/calificaciones/` | Consultar, registrar, modificar nota, eliminar |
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

Resultado observado: **13/13 pruebas OK** (7 de persistencia/integridad y 6 de API). Cubren inserción, consulta, actualización y eliminación; cascadas y restricciones; relación muchos a muchos; reglas de negocio; y respuestas HTTP 200/201/204/400/404/409.

Evidencia de funcionamiento (servidor WSGI real, base ya poblada):

```text
GET  /api/health/                        -> 200 {"status":"ok","persistencia":"Django ORM / SQLite"}
GET  /api/cursos/C01/                    -> 200 {"codigo":"C01","modalidad":"titulada","profesor":{...}}
GET  /api/rendimiento/?documento=2001&curso=C01 -> 200 {"promedio":4.17,"aprobado":true,...}
POST /api/profesores/ (documento 1001 repetido) -> 409 {"error":"Ya existe un profesor con ese código."}
```

Prueba rápida desde Python:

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

Trabajo en la rama `feature/migracion-bd-api-rest`, con un commit por unidad de trabajo:

1. `047cdaa` — MER, modelo relacional y esquema.
2. `d4fd816` — persistencia Django ORM y migraciones.
3. `31aa2bd` — API REST con DRF.

El repositorio no tiene remoto configurado: los commits locales están listos; alta en GitHub, push y PR quedan como decisión humana.

## Limitaciones conocidas

- La API no implementa autenticación ni autorización: está pensada para uso local/desarrollo.
- SQLite es adecuado para la migración progresiva; para múltiples clientes escribiendo en paralelo se recomienda PostgreSQL.
- `SECRET_KEY` tiene un valor por defecto solo de desarrollo; en despliegue se debe proveer `ACADEMICA_SECRET_KEY`.
