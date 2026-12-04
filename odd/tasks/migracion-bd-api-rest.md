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

S9. Condiciones: "Lenguaje de programación: Python. Paradigma: programación orientada a objetos. Aplicar los cuatro pilares de POO. Aplicar los cinco principios SOLID. Utilizar una base de datos relacional. Selección libre del gestor de base de datos. Implementar persistencia permanente. Construir la API REST sin utilizar frameworks que resuelvan automáticamente su implementación, salvo que posteriormente se autorice. Utilizar Git y GitHub para el control de versiones."

S10. Decisión de diseño: SQLite, justificada por cero servidor y disponibilidad en la stdlib; se documenta el tradeoff de concurrencia frente a PostgreSQL.

## Tasks

- T1 — S2-S3, S8-S10 — inline — completada — commit: pendiente de registrar (MER, modelo relacional, diccionario, normalización y `database/schema.sql`)
- T2 — S4, S8 — inline — pendiente — commit: — (repositorio SQL, integración en modelos/servicios, persistencia permanente)
- T3 — S5 — inline — pendiente — commit: — (API REST con `http.server`, serialización JSON y códigos HTTP)
- T4 — S6-S7 — inline — pendiente — commit: — (pruebas, README y evidencias)

## Log

L1: lo que te pedire ahora, es que me ayudes a solventar estos, problemas añadiendolos al proyecto

L2: Decisión preliminar del orchestrator: SQLite por migrate progresiva sin infraestructura; se conserva `RepositorioMemoria` para no romper la aplicación de consola y se agrega `RepositorioSQL` detrás de `IRepositorio`.

L3: Hallazgo previo a la implementación: `GestorCalificaciones.buscar_por_inscripcion` compara con `is`; con hidratación desde SQL ese identity check falla. Debe compararse por identificador (con fallback a documento+código para objetos en memoria).

L4: T1 completada. Verificación: `executescript(schema.sql)` crea 9 tablas (8 de negocio + `sqlite_sequence`), siembra 2 modalidades y rechaza `edad=200` con `CHECK constraint failed`. Se documentó la justificación de SQLite y el tradeoff de concurrencia.
