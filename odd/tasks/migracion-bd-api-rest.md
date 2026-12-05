# Migración progresiva a base de datos relacional y API REST

Objetivo: reemplazar la persistencia temporal del aplicativo de consola por SQLite y exponer las funcionalidades académicas mediante una API REST construida sin frameworks. Rama: `feature/migracion-bd-api-rest`. Entrega: work-unit commits; pruebas con `unittest` (stdlib); RDD activo.

## Specs

S1. "lo que te pedire ahora, es que me ayudes a solventar estos, problemas añadiendolos al proyecto" — alcance autorizado: modelo de datos, integración y API en el proyecto existente.

S2. "Analizar el aplicativo existente, identificar las entidades, atributos, relaciones y reglas de negocio. Diseñar el Modelo Entidad-Relación (MER)."

S3. "Seleccionar un gestor de base de datos, implementar las tablas, relaciones, claves y restricciones. Realizar pruebas de inserción, consulta, actualización y eliminación."

S4. "Adaptar el aplicativo Python para reemplazar el almacenamiento temporal por operaciones sobre la base de datos, conservando la lógica de negocio."

S5. "Exponer las funcionalidades del sistema mediante endpoints, utilizando métodos HTTP, parámetros, serialización JSON y códigos de respuesta HTTP."

S6. "Realizar pruebas de los endpoints, validar reglas de negocio, integridad de datos, manejo de errores y funcionamiento general."

S7. "Consolidar el repositorio, documentar la arquitectura, instrucciones de instalación, ejecución, endpoints y evidencias de funcionamiento."

S8. "Se deberá conservar la relación muchos a muchos entre aprendices y cursos mediante la entidad Inscripcion."

S9. Condiciones: "Lenguaje de programación: Python. Paradigma: programación orientada a objetos. Aplicar los cuatro pilares de POO. Aplicar los cinco principios SOLID. Utilizar una base de datos relacional. Selección libre del gestor de base de datos. Implementar persistencia permanente. Construir la API REST sin utilizar frameworks que resuelvan automáticamente su implementación, salvo que posteriormente se autorice. Utilizar Git y GitHub para el control de versiones." La cláusula de frameworks queda autorizada por S11.

S10. Decisión de diseño: SQLite, justificada por cero servidor y disponibilidad en la stdlib; se documenta el tradeoff de concurrencia frente a PostgreSQL.

S11. "quiero que tengas en cuenta que para resolver este proyecto, recurrimos a manejar el framework de django," — autorización posterior para usar frameworks. Se adopta Django 6.1.4 + Django REST Framework 3.18.3 para la API; Django ORM actúa como adaptador de persistencia sin reemplazar la capa de dominio POO/SOLID.

## Tasks

- T1 — S2-S3, S8-S10 — inline — completada — commit: 76264fc (MER, modelo relacional, diccionario, normalización y `database/schema.sql`)
- T2 — S4, S8, S11 — inline — completada — commit: 24bb5ff (modelos Django con migraciones, `RepositorioDjango`, integración en modelos/servicios, persistencia permanente)
- T3 — S5, S11 — inline — completada — commit: 7fa56df (API REST con Django REST Framework, serialización JSON y códigos HTTP)
- T4 — S6-S7 — inline — completada — commit: d759f92 (pruebas con Django TestCase/APIClient, README y evidencias)

## Log

L1: lo que te pedire ahora, es que me ayudes a solventar estos, problemas añadiendolos al proyecto

L2: Decisión preliminar del orchestrator: SQLite por migrate progresiva sin infraestructura; se conserva `RepositorioMemoria` para no romper la aplicación de consola y se agrega `RepositorioSQL` detrás de `IRepositorio`.

L3: Hallazgo previo a la implementación: `GestorCalificaciones.buscar_por_inscripcion` compara con `is`; con hidratación desde SQL ese identity check falla. Debe compararse por identificador (con fallback a documento+código para objetos en memoria).

L4: T1 completada. Verificación: `executescript(schema.sql)` crea 9 tablas (8 de negocio + `sqlite_sequence`), siembra 2 modalidades y rechaza `edad=200` con `CHECK constraint failed`. Se documentó la justificación de SQLite y el tradeoff de concurrencia. Assess RDD: `medium`, `review_due=false` (`under_budget`).

L5: "quiero que tengas en cuenta que para resolver este proyecto, recurrimos a manejar el framework de django," — reorder: se descarta el `http.server` y el repositorio `sqlite3` crudo planificados. `database/schema.sql` se conserva como diseño físico de referencia; las tablas reales se crean con migraciones de Django y los nombres de tabla se fijan con `db_table` para que coincidan con el MER. Se descarta también el test `tests/test_repositorio_sql.py` (escritura propia no confirmada) y se reemplaza por pruebas Django.

L6: Django y DRF no estaban instalados; se creó `.venv` (ya ignorado por `.gitignore`) y se instalaron django 6.1.4 y djangorestframework 3.18.3. El primer `pip install` falló por red y se completó con `--resume-retries`.

L7: T2 completada. `manage.py makemigrations academia` generó `0001_initial` y se agregó `0002_sembrar_modalidades`; los nombres de tabla/columna se fijaron con `db_table`/`db_column` para coincidir con el MER. Se conservó la capa de dominio: `RepositorioDjango` implementa `IRepositorio` e hidrata objetos POO. Se corrigió el `identity check` de `GestorCalificaciones` por comparación de documento+código y se hizo persistir la asignación de profesor y la modificación de nota. Verificación: `manage.py test academia.tests.test_repositorio` → 7/7 OK. Nota de prueba: SQLite difiere FK en transacciones de `TestCase`, se fuerza con `connection.check_constraints()`.

L8: RDD sobre el commit 24bb5ff: assess `high` por `process_boundary` en `manage.py`; consentimiento otorgado por el usuario ("Revisar este cambio" → `granted`); 3 lentes ejecutadas y revisión aprobada con 9 hallazgos no bloqueantes; receipt quemado con `review.acknowledged/v1`.

L9: Los hallazgos no bloqueantes se aplicaron dentro de T3: `transaction.atomic()` en la reescritura de notas, `prefetch_related('nota_set')`, reversión segura de `0002`, `SECRET_KEY`/`DEBUG`/`ALLOWED_HOSTS` desde entorno y validación de rangos en serializers. Autenticación/autorización de DRF queda documentada como limitación: no fue solicitada y el API es local de desarrollo.

L10: T3 completada. API DRF sin ModelViewSet: `APIView` + serializers de entrada + funciones de salida JSON; 19 rutas bajo `/api/`; mapeo de errores 400/404/409 y 201/204. Verificación: `manage.py test academia` → 13/13 OK. Se agregaron métodos de actualización y eliminación a `GestionAcademica` para exponerlos sin saltarse la capa de dominio. Assess RDD sobre 24bb5ff: `medium`, `review_due=false` (`under_budget`).

L11: T4 completada. README reescrito con arquitectura, instalación, ejecución, endpoints, reglas, pruebas, evidencias y limitaciones; `ejecutar.sh` se restauró a su forma original tras el incidente de revisión (ver L12); se corrigió la sección de pruebas de `documentacion/modelo_relacional.md` que apuntaba al módulo descartado. Evidencia HTTP real con `wsgiref`: health 200, curso 200, rendimiento 200 con promedio 4.17, duplicado 409. Verificación final: `manage.py check` sin issues, `makemigrations --check` sin cambios, `manage.py test academia` 13/13 OK, consola inicia.

L12: Revisión de 5faaaca: assess `high` por `shell_process`/`shell_source` en `ejecutar.sh`; consentimiento `granted`; risk sin hallazgos, readability con 2 WARNING y reliability rechazado en admisión por contradicción entre `inspection.status` y su evidencia. Los relances posteriores devolvieron `lens_already_in_progress`, quedando la línea sin receipt. Fix-forward: se revierte el cambio de `ejecutar.sh` (único disparador de riesgo), se corrigen las 2 advertencias de documentación y se somete un nuevo candidato; la línea inconclusa queda registrada, sin PASS inventado.

Risk: item 5 (Django entry point y dependencias; revisión nativa aprobada para 24bb5ff y assess `medium` para 7fa56df).

L13: Cierre original. Commits de la feature: 76264fc, 24bb5ff, 7fa56df, 5faaaca (supersedido por fix-forward) y d759f92. Assess final sobre 7fa56df: `passive`, sin revisión. Verificación final repetida: `manage.py test academia` 13/13 OK y `manage.py check` sin issues.

L14: El usuario pidió gestionar la subida a GitHub y adaptar el workflow de pareja de `semana-2/GI`. Se analizó `gestion-interna/MANUAL_SUBIDA.md` (repo `sistema-gestion-academica`, ZIP `proyecto-fuente.zip`, rama compartida, PR fusionado por el otro, identidades Sergio/Rocha). Se creó `documentacion/GUIA_SUBIDA_PAREJA.md` con turnos para los dos, se generó `entrega-pareja/proyecto-migrado.zip` (57 archivos, sin `.git`/`.venv`/DB) y se verificó extrayéndolo en `/tmp/opencode/zipcheck`: `check` limpio y 13/13 tests. Se configuró `origin` localmente; no se contactó GitHub en ese momento. Push/PR y tag quedaron pendientes de autorización de credenciales.

L15: El usuario autorizó "Usar credenciales ya configuradas". `git fetch origin` mostró que el historial remoto fue reescrito (sin base común con `main` local; `origin/main` solo difiere en los nombres de integrantes del README). Para no ensuciar el PR se hizo backup local en `feature/migracion-bd-api-rest-local-backup` y se rebasearon los 8 commits sobre `origin/develop` (`git rebase --onto origin/develop 5a11ff5 ...`), conservando los nombres completos del README remoto. Los hashes de la feature pasaron a 76264fc, 24bb5ff, 7fa56df, 5faaaca, d759f92, dfd221f, c5726b3 y a5d5fe3.

L16: Push realizado con las credenciales autorizadas: `feature/migracion-bd-api-rest` (a006723) y tag `v2.0.0` (40dffa3) confirmados en `git ls-remote`. Revisión final aprobada y receipt quemado (`review-6e5d7462dab8e3cb`). Queda para Rocha: bajarse la rama compartida, agregar su commit con su identidad y fusionar el PR a `develop`; Sergio cierra con merge `develop` → `main`. No se creó el PR (se hace en GitHub).
