#!/usr/bin/env bash
# Ejecuta la consola con el entorno virtual del proyecto cuando existe.
if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
else
    PYTHON="python3"
fi
"$PYTHON" -B main.py "$@"
