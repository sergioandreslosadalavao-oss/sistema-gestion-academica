# Sistema de Gestión Académica

Aplicación de consola desarrollada en Python para administrar los procesos académicos de una institución de formación titulada y complementaria: profesores, aprendices, cursos, inscripciones, calificaciones e informes.

El proyecto aplica los cuatro pilares de la Programación Orientada a Objetos y los cinco principios SOLID. No usa frameworks, librerías externas ni base de datos: la persistencia es temporal y los datos viven en memoria mientras el programa está abierto.

## Integrantes

- Beimar Alejandro Rocha Suarez
- Sergio Andres Losada Lavao

## Requisitos

- Python 3.10 o superior.
- Git (solo para el control de versiones).
- No requiere `pip`, ni conexión a internet, ni servidor de base de datos.

## Estructura del proyecto

```
sistema-gestion-academica/
├── main.py
├── ejecutar.sh
├── README.md
├── .gitignore
└── src/
    ├── __init__.py
    ├── interfaces/
    │   ├── i_registrable.py
    │   ├── i_gestionable.py
    │   ├── i_buscable.py
    │   └── i_repositorio.py
    ├── modelos/
    │   ├── persona.py
    │   ├── profesor.py
    │   ├── aprendiz.py
    │   ├── curso.py
    │   ├── modalidad.py
    │   ├── inscripcion.py
    │   └── calificacion.py
    ├── repositorios/
    │   └── repositorio_memoria.py
    ├── servicios/
    │   ├── gestor_profesores.py
    │   ├── gestor_aprendices.py
    │   ├── gestor_cursos.py
    │   ├── gestor_inscripciones.py
    │   ├── gestor_calificaciones.py
    │   ├── generador_informes.py
    │   └── gestion_academica.py
    └── ui/
        └── menu.py
```

## Ejecución

Desde la raíz del proyecto:

```bash
./ejecutar.sh
```

o directamente:

```bash
python3 -B main.py
```

La opción `-B` evita que se creen carpetas `__pycache__`.

## Menú principal

```
1. Gestión de profesores
2. Gestión de aprendices
3. Gestión de cursos
4. Inscripciones
5. Calificaciones
6. Informes académicos
0. Salir
```

## Funcionalidades

### Profesores

- Registrar nombre, documento, edad, profesión, código y especialidad.
- Listar y consultar profesores.
- Buscar por documento o por código.
- Consultar los cursos asignados a cada profesor.

### Aprendices

- Registrar nombre, documento, edad, teléfono, correo y dirección.
- Listar y consultar aprendices.
- Buscar por documento.
- Consultar los cursos en los que está inscrito.

### Cursos

- Registrar código, nombre, descripción y duración en horas.
- Elegir modalidad: formación titulada o complementaria.
- Asignar un profesor responsable.
- Listar cursos, buscar por código y consultar los aprendices inscritos.

### Inscripciones

- Relación muchos a muchos entre aprendices y cursos.
- Fecha de inscripción automática.
- Estados permitidos: `activo`, `retirado`, `completado`.
- Control de inscripciones duplicadas.
- Consultar cursos por aprendiz y aprendices por curso.

### Calificaciones

- Registrar tres o más notas por inscripción.
- Modificar y consultar notas.
- Validar notas entre `0.0` y `5.0`.
- Calcular el promedio con dos decimales.
- Aprobar desde `3.0`.
- Asociar cada calificación con su aprendiz y su curso.

### Informes

- Informe académico por aprendiz.
- Informe académico por curso.
- Informe general con promedio global.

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

## Clases principales

| Clase | Responsabilidad |
| --- | --- |
| `Persona` | Clase abstracta con nombre, documento, edad y contrato común. |
| `Profesor` | Administra los datos académicos del profesor. |
| `Aprendiz` | Administra los datos del aprendiz y su contacto. |
| `Curso` | Administra código, nombre, descripción, duración, modalidad y profesor. |
| `Modalidad` | Clase abstracta para formación titulada y complementaria. |
| `Inscripcion` | Relaciona un aprendiz con un curso, con fecha y estado. |
| `Calificacion` | Administra las notas de una inscripción, el promedio y la aprobación. |
| `GestionAcademica` | Coordina los gestores y expone las operaciones del sistema. |
| `Menu` | Interfaz de consola con validación de errores. |

## Programación Orientada a Objetos

| Pilar | Aplicación en el proyecto |
| --- | --- |
| Encapsulamiento | Atributos privados como `__nombre`, `__documento` y `__notas`, con getters y setters validados. |
| Abstracción | `Persona` y `Modalidad` son clases abstractas con `abc` y `@abstractmethod`. |
| Herencia | `Profesor` y `Aprendiz` heredan de `Persona`; las modalidades heredan de `Modalidad`. |
| Polimorfismo | `Profesor` y `Aprendiz` sobrescriben `mostrar_informacion()` y `obtener_rol()` con comportamientos distintos. |

## Principios SOLID

| Principio | Aplicación en el proyecto |
| --- | --- |
| S — Responsabilidad única | Cada modelo, gestor, repositorio y la interfaz gráfica tienen una responsabilidad concreta. |
| O — Abierto/cerrado | Se pueden agregar nuevas modalidades creando clases hijas de `Modalidad`, sin modificar `Curso`. |
| L — Sustitución de Liskov | `Profesor` y `Aprendiz` se usan donde se espera un objeto `Persona`. |
| I — Segregación de interfaces | Interfaces pequeñas: `IRegistrable`, `IListable`, `IBuscablePorDocumento`, `IBuscablePorCodigo` e `IRepositorio`. |
| D — Inversión de dependencias | Los gestores dependen de `IRepositorio`, y `GestionAcademica` recibe sus colaboradores por constructor. |

## Diagrama de clases

```
Persona (abstracta)
├── Profesor
└── Aprendiz

Modalidad (abstracta)
├── FormacionTitulada
└── FormacionComplementaria

Curso --> Profesor
Inscripcion --> Aprendiz
Inscripcion --> Curso
Calificacion --> Inscripcion

Menu --> GestionAcademica --> Gestores --> IRepositorio --> RepositorioMemoria
```

## Control de versiones

El repositorio se trabaja con las siguientes ramas:

- `main`: versión principal y estable.
- `develop`: integración del desarrollo.
- `feature/gestion-profesores`
- `feature/gestion-aprendices`
- `feature/gestion-cursos`
- `feature/inscripciones`
- `feature/calificaciones`

Cada funcionalidad se desarrolla en su rama `feature/*` y se integra a `develop` mediante un merge. Cuando `develop` está estable, se integra a `main`. La entrega final está marcada con el tag `v1.0.0`.

## Prueba rápida

```bash
python3 -B -c "
from main import construir_sistema

g = construir_sistema()
g.registrar_profesor('Ana Pérez', '1001', 35, 'Ingeniera', 'P01', 'Python')
g.registrar_aprendiz('Juan Gómez', '2001', 20, '3001234567', 'juan@correo.com', 'Calle 1')
g.registrar_curso('C01', 'Python Básico', 'Curso introductorio', 40, 'titulada')
g.asignar_profesor_a_curso('C01', 'P01')
g.inscribir_aprendiz('2001', 'C01')
g.registrar_calificaciones('2001', 'C01', [4.0, 3.5, 5.0])
print(g.consultar_rendimiento('2001', 'C01'))
print(g.generar_informe_general())
"
```

Resultado esperado en la última línea:

```
Promedio: 4.17 | APROBADO
```
