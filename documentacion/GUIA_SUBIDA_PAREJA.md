# Guía de subida y trabajo en pareja — Migración a Django + API REST

Esta guía adapta el `MANUAL_SUBIDA.md` de la semana 2 al nuevo trabajo: migrar el aplicativo de consola a persistencia con Django ORM y exponer una API REST con Django REST Framework. **Cada integrante trabaja desde su propio computador y con su propia cuenta de GitHub.**

Repositorio:

```text
https://github.com/sergioandreslosadalavao-oss/sistema-gestion-academica.git
```

Identidades de los commits (la misma de la semana 2):

| Integrante | Nombre | Correo |
| --- | --- | --- |
| Sergio | `Sergio` | `sergioandreslosadalavao@gmail.com` |
| Rocha | `Rocha` | `288475946+Alejo-crtl@users.noreply.github.com` |

---

## 1. Qué cambió respecto de la semana 2

La semana 2 entregó el aplicativo de consola con persistencia temporal (`main`, `develop`, cinco ramas `feature/*` y tag `v1.0.0`). Esta entrega agrega:

- `documentacion/` y `database/schema.sql`: MER, modelo relacional y esquema.
- `academia/`: modelos ORM, dos migraciones, serializers, vistas, URLs y pruebas.
- `config/` y `manage.py`: proyecto Django.
- `src/repositorios/repositorio_django.py` y `src/fabrica.py`: persistencia sin romper la capa POO/SOLID.
- `requirements.txt`: Django 6.1.4 y djangorestframework 3.18.3.
- README actualizado con arquitectura, instalación, endpoints y evidencias.

La rama nueva se llama **`feature/migracion-bd-api-rest`**. No reemplaza a las ramas anteriores: se crea a partir de `develop`.

---

## 2. Antes de empezar (los dos)

Necesitan Python 3.10 o superior, Git y una cuenta de GitHub. Rocha debe aceptar la invitación como colaboradora antes de hacer `push`.

Si GitHub pide contraseña al hacer `push`, usen un **token personal** (`Settings → Developer settings → Personal access tokens → Tokens (classic)`), con permiso `repo`. En Windows, Git Credential Manager normalmente abre el navegador.

### 2.1 Sergio prepara y envía el paquete

Se generó este archivo para enviar:

```text
entrega-pareja/proyecto-migrado.zip
```

El ZIP contiene **solo código y documentación**: no incluye `.git`, `.venv`, `datos/*.db`, `__pycache__` ni guías internas. Envíalo a Rocha junto con esta guía.

### 2.2 Cada uno descomprime el ZIP en su máquina

Sergio (Linux):

```bash
mkdir -p ~/fuente
unzip -o ~/Descargas/ccp/semana\ 3/entrega-pareja/proyecto-migrado.zip -d ~/fuente
ls ~/fuente
```

Rocha (Linux/macOS):

```bash
mkdir -p ~/fuente
unzip -o RUTA_DEL_ZIP -d ~/fuente
ls ~/fuente
```

Windows: clic derecho sobre el ZIP → **Extraer todo** → `C:\Users\TU-USUARIO\fuente`. En Git Bash esa carpeta es `~/fuente`.

Deben ver `README.md`, `manage.py`, `main.py`, `academia/`, `config/`, `database/`, `documentacion/`, `src/` y `requirements.txt`.

---

## 3. Mapa de turnos de la nueva entrega

| Turno | Quién | Desde | Qué hace | Quién fusiona |
| --- | --- | --- | --- | --- |
| 1 | Sergio | su PC | Rama `feature/migracion-bd-api-rest`, copia el código, commitea, pushea y abre PR a `develop` | Rocha |
| 2 | Rocha | su PC | Se baja la misma rama, valida, agrega su commit (tests/documentación) y pushea | Rocha |
| 3 | Rocha | GitHub | Fusiona el PR a `develop` (sin borrar la rama) | — |
| 4 | Sergio | su PC | Fusiona `develop` en `main` y crea el tag de la nueva entrega | — |

Igual que en la semana 2: **los dos trabajan en la misma rama compartida**, y quien fusiona es el otro integrante.

---

## 4. Turno 1 — Sergio sube la migración

Clona el repositorio si aún no lo tiene, y configura su identidad:

```bash
cd ~
git clone https://github.com/sergioandreslosadalavao-oss/sistema-gestion-academica.git
cd sistema-gestion-academica

git config user.name "Sergio"
git config user.email "sergioandreslosadalavao@gmail.com"

git checkout develop
git pull origin develop
git checkout -b feature/migracion-bd-api-rest
```

Copia el proyecto migrado **sin copiar `.git` ni `.venv`**:

```bash
cp ~/fuente/README.md ~/fuente/requirements.txt ~/fuente/manage.py ~/fuente/main.py ~/fuente/ejecutar.sh ~/fuente/.gitignore .
cp -r ~/fuente/documentacion ~/fuente/database ~/fuente/academia ~/fuente/config ~/fuente/src .
mkdir -p datos
cp ~/fuente/datos/.gitkeep datos/
```

Commits por unidad de trabajo (o un único commit si el docente pide menos):

```bash
git add documentacion database
git commit -m "docs(db): add ER model, relational design and SQLite schema"

git add academia config manage.py requirements.txt src datos/.gitkeep .gitignore
git commit -m "feat(db): persist academic domain with Django ORM and migrations"

git add academia/views.py academia/serializers.py academia/urls.py academia/tests src/servicios
git commit -m "feat(api): expose academic operations through Django REST Framework"

git add README.md
git commit -m "docs: document Django setup, REST endpoints and verification evidence"

git push -u origin feature/migracion-bd-api-rest
```

Luego en GitHub: **Compare & pull request**. Verificar:

```text
base: develop  ←  compare: feature/migracion-bd-api-rest
```

Crea el PR y avísale a Rocha. **No lo fusiones todavía.**

---

## 5. Turno 2 — Rocha agrega su parte

Rocha acepta la invitación, clona y se baja la rama compartida:

```bash
cd ~
git clone https://github.com/sergioandreslosadalavao-oss/sistema-gestion-academica.git
cd sistema-gestion-academica

git config user.name "Rocha"
git config user.email "288475946+Alejo-crtl@users.noreply.github.com"

git fetch origin
git checkout -b feature/migracion-bd-api-rest origin/feature/migracion-bd-api-rest
```

Instala y verifica en su máquina:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py test academia -v 1
```

Debe dar **13 pruebas OK**. Si algo falla, corrígelo en tu commit (por eso tu participación es real, no solo revisar).

Agrega mejoras propias, por ejemplo validación de endpoints faltantes o documentación de las pruebas. Un commit suficiente:

```bash
git add academia/tests documentacion
git commit -m "test(api): validate REST rules and document evidence"

git push origin feature/migracion-bd-api-rest
```

El PR de Sergio se actualiza automáticamente con este commit. Avisale que ya puede fusionar.

---

## 6. Turno 3 — Rocha fusiona el PR

En GitHub: **Pull requests → el PR → Merge pull request → Confirm merge**.

> **NO pulses “Delete branch”.** La rama `feature/migracion-bd-api-rest` debe quedar en el repositorio final, igual que las cinco ramas de la semana 2.

Después, cada uno actualiza su copia local:

```bash
git checkout develop
git pull origin develop
```

---

## 7. Turno 4 — Sergio cierra la entrega

En GitHub: **Pull requests → New pull request**:

```text
base: main  ←  compare: develop
```

Merge → Confirm merge. Luego crea el tag de la nueva entrega:

```bash
git checkout main
git pull origin main
git tag -a v2.0.0 -m "Entrega Fase 1: base de datos relacional y API REST"
git push origin v2.0.0
```

> El tag `v1.0.0` ya existe y no se toca. Si la consigna exige otro nombre de tag, usa ese en lugar de `v2.0.0`.

---

## 8. Verificación final (los dos)

```bash
git fetch --all --tags
git ls-remote --heads origin
git ls-remote --tags origin
git log --all --format='%an <%ae>' | sort | uniq -c
```

Deben aparecer, como mínimo:

```text
refs/heads/main
refs/heads/develop
refs/heads/feature/gestion-profesores
refs/heads/feature/gestion-aprendices
refs/heads/feature/gestion-cursos
refs/heads/feature/inscripciones
refs/heads/feature/calificaciones
refs/heads/feature/migracion-bd-api-rest
refs/tags/v1.0.0
refs/tags/v2.0.0
```

La rama por defecto en GitHub debe ser `main`.

Prueba funcional desde `main`:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py test academia -v 1
python manage.py runserver 0.0.0.0:8000
```

Abrir `http://127.0.0.1:8000/api/health/` debe responder `200 OK`.

---

## 9. Qué NO se sube

- `.venv/`, `datos/*.db`, `__pycache__/` y `*.pyc`.
- `gestion-interna/`, ZIPs, guías internas ni respaldos.
- El `.git` del ZIP (cada persona usa el historial de su propio clone).

---

## 10. Si algo sale mal

**`remote origin already exists`**

```bash
git remote set-url origin https://github.com/sergioandreslosadalavao-oss/sistema-gestion-academica.git
```

**`Updates were rejected because the remote contains work...`**

```bash
git pull origin develop
```

**Commit con el autor equivocado (solo en el último commit)**

```bash
git commit --amend --author="Rocha <288475946+Alejo-crtl@users.noreply.github.com>"
git push --force-with-lease
```

**Ver qué subió cada uno**

```bash
git log --all --author="Rocha" --oneline
git log --all --author="Sergio" --oneline
```

---

## 11. Reglas finales

1. Antes de cada turno: `git checkout develop` y `git pull origin develop`.
2. Nunca commitear directo en `main`: solo recibe el merge final de `develop`.
3. No borrar ramas `feature/*` al fusionar.
4. Cada tarea termina en GitHub con un `push` o con el merge del PR.
5. El ZIP se envía a ambos; cada integrante trabaja en su propio clone y con su propia identidad.
