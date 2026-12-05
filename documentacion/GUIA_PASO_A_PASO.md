# Guía Paso a Paso: Sistema de Gestión Académica en Python con Django y PostgreSQL

Esta guía explica cómo configurar y ejecutar paso a paso la API REST del **Sistema de Gestión Académica** utilizando **Python**, **Django**, **Django REST Framework (DRF)** y **PostgreSQL**, conservando la arquitectura POO/SOLID en `src/`.

---

## 1. Requisitos previos e instalación de Python

Antes de comenzar, asegúrate de tener instalado:

- **Python 3.10 o superior**: verifica con `python --version` (o `python3 --version` en Ubuntu)
- **PostgreSQL** (incluye `psql` o pgAdmin) **o Docker**: verifica con `psql --version` o `docker --version`
- **Git**: para control de versiones

Si aún no tienes Python o el soporte para entornos virtuales (`venv`), instálalo según tu sistema operativo:

### Windows

1. **Con `winget` (recomendado, desde PowerShell):**
   ```powershell
   winget install Python.Python.3.12
   ```
   *(Cierra y vuelve a abrir PowerShell después de instalar para que se actualice el `PATH`).*

2. **Instalador oficial:** Descarga el instalador desde [python.org/downloads](https://www.python.org/downloads/) y asegúrate de marcar la casilla **"Add python.exe to PATH"** antes de pulsar *Install Now*.

Verifica la instalación:
```powershell
python --version
```

### Ubuntu (y derivados basados en Debian)

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
python3 --version
```

### CachyOS (y derivados basados en Arch Linux)

```bash
sudo pacman -Syu python python-pip
python --version
```

---

## 2. Ubicarse en la carpeta del proyecto y crear el entorno virtual

Abre una terminal (PowerShell en Windows o bash/zsh en Linux/macOS):

```powershell
# 1. Ingresar a la carpeta del proyecto
cd "ruta\a\ejercicioPoo"

# 2. Crear el entorno virtual
python -m venv .venv

# 3. Activar el entorno virtual
# En Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# En Linux (Ubuntu / CachyOS) / macOS:
# source .venv/bin/activate
```

> **Nota (Windows PowerShell):** Si aparece un error de política de ejecución al activar `.venv`, ejecuta primero:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

---

## 3. Instalar dependencias

Con el entorno virtual activado, instala Django, Django REST Framework, el conector de PostgreSQL (`psycopg[binary]`), `python-dotenv` y `drf-spectacular` desde `requirements.txt`:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

El archivo `requirements.txt` del proyecto incluye:

```text
Django==6.1.4
djangorestframework==3.18.3
psycopg[binary]>=3.2
python-dotenv>=1.0
drf-spectacular>=0.28
```

---

## 4. Configurar variables de entorno (`.env.example` y `.env`)

1. En la raíz del proyecto (junto a `manage.py`) ya existe la plantilla `.env.example` para documentar las variables requeridas sin incluir credenciales reales en Git:

```env
SECRET_KEY=cambia-esta-clave-secreta-en-produccion
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=academica_db
DB_USER=academica_user
DB_PASSWORD=tu_password_segura
DB_HOST=localhost
DB_PORT=5432

# Variables para el contenedor Docker de PostgreSQL (--env-file .env)
POSTGRES_DB=academica_db
POSTGRES_USER=academica_user
POSTGRES_PASSWORD=tu_password_segura
```

2. A partir de esa plantilla, crea tu archivo `.env` (excluido en `.gitignore`):

```powershell
# En Windows (PowerShell):
Copy-Item .env.example .env
# En Linux / macOS / Git Bash:
# cp .env.example .env
```

---

## 5. Crear la base de datos en PostgreSQL

Puedes levantar PostgreSQL usando **Docker** (Opción A) o conectarte a una **instalación local** (Opción B).

### Opción A: Crear un contenedor Docker con PostgreSQL

1. Asegúrate de que las credenciales en `.env` (`DB_NAME`, `DB_USER`, `DB_PASSWORD`) coincidan exactamente con `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`.

2. Si ya existe un contenedor previo llamado `postgres_academica` y deseas recrearlo, elimínalo primero:

```bash
docker rm -f postgres_academica
```

3. Ejecuta el siguiente comando para crear e iniciar el contenedor con las credenciales de `.env`:

**En Linux / macOS / Git Bash:**
```bash
docker run -d \
  --name postgres_academica \
  --env-file .env \
  -p 5432:5432 \
  -v postgres_academica_data:/var/lib/postgresql/data \
  postgres:16
```

**En Windows (PowerShell):**
```powershell
docker run -d `
  --name postgres_academica `
  --env-file .env `
  -p 5432:5432 `
  -v postgres_academica_data:/var/lib/postgresql/data `
  postgres:16
```

Comandos útiles para gestionar el contenedor:
```bash
docker ps
docker stop postgres_academica
docker start postgres_academica
docker exec -it postgres_academica psql -U academica_user -d academica_db
```

#### ¿Qué pasa si el puerto `5432` está ocupado?

Si aparece `failed to bind host port ... 5432/tcp: address already in use`:
1. Detén el PostgreSQL local (`services.msc` en Windows o `sudo systemctl stop postgresql` en Linux) y ejecuta `docker start postgres_academica`, **o**
2. Mapea otro puerto en tu máquina (ej. `-p 5433:5432`) y actualiza `DB_PORT=5433` en tu `.env`.

### Opción B: PostgreSQL instalado localmente

Conéctate a PostgreSQL usando `psql` (o desde **pgAdmin**):

```powershell
psql -U postgres
```

Dentro de la consola de PostgreSQL, crea la base de datos y el usuario del proyecto:

```sql
CREATE DATABASE academica_db;
CREATE USER academica_user WITH PASSWORD 'tu_password_segura';
ALTER ROLE academica_user SET client_encoding TO 'utf8';
ALTER ROLE academica_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE academica_user SET timezone TO 'America/Bogota';
GRANT ALL PRIVILEGES ON DATABASE academica_db TO academica_user;

-- En PostgreSQL 15+, otorga permisos sobre el esquema public:
\c academica_db
GRANT ALL ON SCHEMA public TO academica_user;
\q
```

---

## 6. Estructura del proyecto Django (`config/`, `academia/` y `src/`)

La estructura del proyecto combina Django/DRF con la capa de dominio POO/SOLID original:

```text
ejercicioPoo/
├── academia/
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── 0002_sembrar_modalidades.py
│   ├── tests/
│   │   ├── test_api.py
│   │   └── test_repositorio.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py          # Persona, Profesor, Aprendiz, Modalidad, Curso, Inscripcion, Calificacion, Nota
│   ├── serializers.py     # Serializers y validaciones de entrada
│   ├── urls.py            # Rutas bajo /api/
│   └── views.py           # Vistas DRF conectadas a GestionAcademica
├── config/
│   ├── asgi.py
│   ├── settings.py        # Configuración con .env, PostgreSQL, DRF y drf-spectacular
│   ├── urls.py            # admin/, api/ y api/docs/
│   └── wsgi.py
├── documentacion/
│   ├── mer.md             # Análisis POO, entidades y MER
│   └── modelo_relacional.md
├── src/
│   ├── interfaces/        # IRepositorio e interfaces segregadas
│   ├── modelos/           # Entidades de dominio POO
│   ├── repositorios/      # RepositorioDjango (ORM) y RepositorioMemoria
│   ├── servicios/         # Gestores, GestionAcademica y GeneradorInformes
│   ├── ui/                # Menú de consola
│   └── fabrica.py         # FabricaDjango + construir_sistema()
├── .env                   (creado a partir de .env.example)
├── .env.example
├── .gitignore
├── manage.py
├── main.py                # Ejecución en modo consola
└── requirements.txt
```

---

## 7. Configurar `config/settings.py`

`config/settings.py` carga `.env` con `python-dotenv`, registra `rest_framework`, `drf_spectacular` y `academia`, y conecta PostgreSQL:

```python
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-desarrollo-local-academica")
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Terceros
    "rest_framework",
    "drf_spectacular",
    # Apps locales
    "academia",
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "academica_db"),
        "USER": os.getenv("DB_USER", "academica_user"),
        "PASSWORD": os.getenv("DB_PASSWORD", "tu_password_segura"),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}
```

---

## 8. Modelos, Serializers, Vistas, Rutas y Admin (`academia/`)

### 8.1 Modelos (`academia/models.py`)

Representan el modelo relacional del sistema académico:
- `Persona` (supertipo con `tipo`, `nombre`, `documento` único, `edad` con `CheckConstraint` 0..120)
- `Profesor` (especialización 1:1 con `Persona`, `codigo` único, `profesion`, `especialidad`)
- `Aprendiz` (especialización 1:1 con `Persona`, `telefono`, `email`, `direccion`)
- `Modalidad` (`titulada` y `complementaria`, sembradas en `0002_sembrar_modalidades.py`)
- `Curso` (`codigo` único, `nombre`, `descripcion`, `duracion_horas > 0`, FK a `Modalidad` y `Profesor`)
- `Inscripcion` (resuelve la relación N:M entre `Aprendiz` y `Curso`, con `UniqueConstraint(id_aprendiz, id_curso)`, `fecha`, `estado`)
- `Calificacion` (1:1 con `Inscripcion`) y `Nota` (`numero`, `valor` 0.0..5.0)

### 8.2 Serializers (`academia/serializers.py`)

Validan los datos JSON de entrada para creación/actualización de profesores, aprendices, cursos, asignación de profesor, inscripciones, estados, calificaciones y modificación de notas, y serializan los objetos de dominio devueltos por `GestionAcademica`.

### 8.3 Vistas (`academia/views.py`)

Las vistas basadas en `APIView` (`BaseAPIView` con el decorador `@con_sistema`) conectan cada método HTTP (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) con `GestionAcademica`, conservando todas las reglas de negocio y devolviendo códigos `200`, `201`, `204`, `400`, `404` y `409`.

### 8.4 Rutas de la app (`academia/urls.py`)

Incluye las rutas de `health/`, `profesores/`, `aprendices/`, `cursos/`, `modalidades/`, `inscripciones/`, `calificaciones/`, `rendimiento/` e `informes/`.

### 8.5 Rutas principales (`config/urls.py`)

Registra `/admin/`, `/api/` y las rutas de Swagger/ReDoc (`api/schema/`, `api/docs/`, `api/redoc/`).

### 8.6 Panel de administración (`academia/admin.py`)

Registra todas las entidades (`Persona`, `Profesor`, `Aprendiz`, `Modalidad`, `Curso`, `Inscripcion`, `Calificacion`, `Nota`) para poder gestionarlas desde `/admin/`.

---

## 9. Ejecutar migraciones y levantar el servidor

Aplica las migraciones en PostgreSQL (incluyendo la siembra automática de `modalidad`), crea un superusuario (opcional, para `/admin/`) e inicia el servidor:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

El servidor quedará disponible en: `http://127.0.0.1:8000/`

Para ejecutar las pruebas automatizadas:
```powershell
python manage.py test academia -v 2
```

---

## 10. Probar la API

### Endpoints disponibles

| Método | URL | Descripción |
| :--- | :--- | :--- |
| `GET` | `/api/health/` | Verifica que la API responde |
| `GET` / `POST` | `/api/profesores/` | Lista / registra profesor |
| `GET` / `PUT` / `DELETE` | `/api/profesores/{documento}/` | Consulta / actualiza / elimina profesor |
| `GET` | `/api/profesores/{documento}/cursos/` | Cursos a cargo del profesor |
| `GET` / `POST` | `/api/aprendices/` | Lista / registra aprendiz |
| `GET` / `PUT` / `DELETE` | `/api/aprendices/{documento}/` | Consulta / actualiza / elimina aprendiz |
| `GET` | `/api/aprendices/{documento}/cursos/` | Cursos inscritos del aprendiz |
| `GET` / `POST` | `/api/cursos/` | Lista / crea curso |
| `GET` / `PUT` / `DELETE` | `/api/cursos/{codigo}/` | Consulta / actualiza / elimina curso |
| `GET` | `/api/cursos/{codigo}/aprendices/` | Aprendices inscritos en el curso |
| `POST` | `/api/cursos/{codigo}/profesor/` | Asigna profesor responsable (`codigo_profesor`) |
| `GET` | `/api/modalidades/` | Catálogo de modalidades |
| `GET` / `POST` | `/api/inscripciones/` | Lista / inscribe aprendiz |
| `GET` / `PATCH` / `DELETE` | `/api/inscripciones/{documento}/{codigo}/` | Consulta / cambia estado / elimina inscripción |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/calificaciones/` | Consulta, registra, modifica nota o elimina |
| `GET` | `/api/rendimiento/?documento=&curso=` | Calcula promedio y aprobación |
| `GET` | `/api/informes/aprendiz/?documento=` | Informe por aprendiz |
| `GET` | `/api/informes/curso/?codigo=` | Informe por curso |
| `GET` | `/api/informes/general/` | Informe general |

### Ejemplos con PowerShell (`Invoke-RestMethod`) o `curl`

**1. Health check:**
```powershell
curl http://127.0.0.1:8000/api/health/
```

**2. Registrar un profesor (`POST`):**
```powershell
curl -X POST http://127.0.0.1:8000/api/profesores/ `
  -H "Content-Type: application/json" `
  -d '{"nombre":"Ana Pérez","documento":"1001","edad":35,"profesion":"Ingeniera","codigo":"P01","especialidad":"Python"}'
```

**3. Listar profesores (`GET`):**
```powershell
curl http://127.0.0.1:8000/api/profesores/
```

---

## 11. Configurar hosts permitidos (`ALLOWED_HOSTS`) para un front-end externo

1. **Actualizar `ALLOWED_HOSTS` en `.env`:**
   ```env
   ALLOWED_HOSTS=127.0.0.1,localhost,192.168.1.50
   ```
2. **Iniciar Django escuchando en todas las interfaces (`0.0.0.0`):**
   ```powershell
   python manage.py runserver 0.0.0.0:8000
   ```
3. **Nota sobre CORS:** Si el front-end corre en un navegador desde otro origen (ej. `http://192.168.1.80:5173`), instala `django-cors-headers` y configura `CORS_ALLOWED_ORIGINS` en `config/settings.py`.

---

## 12. Documentación interactiva con Swagger (`drf-spectacular`)

El proyecto ya incluye `drf-spectacular` configurado en `config/settings.py` y `config/urls.py`. Con el servidor iniciado (`python manage.py runserver`), abre en tu navegador:

- **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
- **ReDoc:** `http://127.0.0.1:8000/api/redoc/`
- **Esquema OpenAPI:** `http://127.0.0.1:8000/api/schema/`

---

## 13. Resumen de archivos incluidos en el proyecto

- `requirements.txt`: dependencias (`Django`, `djangorestframework`, `psycopg[binary]`, `python-dotenv`, `drf-spectacular`).
- `.env.example`: plantilla de variables de entorno para Django y PostgreSQL.
- `.gitignore`: archivos excluidos de Git (`.venv/`, `.env`, `__pycache__/`, `datos/*.db`).
- `manage.py`: utilidad de comandos de Django.
- `config/`: configuración principal del proyecto Django con PostgreSQL y Swagger.
- `academia/`: modelos ORM del sistema académico, migraciones, serializers, vistas REST, admin, rutas y pruebas.
- `src/`: capa de dominio POO/SOLID, `RepositorioDjango` y `main.py` (consola).
- `documentacion/`: `mer.md` y `modelo_relacional.md` (entregables de Fase 1).
