#!/usr/bin/env bash
# Instala uv 0.13.13 y sincroniza las dependencias de 101_SpecLab.
# Uso: ./install.sh            (instala y sincroniza)
#      ./install.sh --upgrade  (además actualiza uv.lock a las últimas versiones compatibles)
set -euo pipefail

UV_VERSION="0.13.13"
cd "$(dirname "$0")"

# 1. Instalar uv en la versión fijada si no está ya presente.
if command -v uv >/dev/null 2>&1 && [ "$(uv --version | awk '{print $2}')" = "$UV_VERSION" ]; then
    echo "uv $UV_VERSION ya está instalado."
else
    echo "Instalando uv $UV_VERSION..."
    instalador="$(mktemp)"
    if curl -LsSf "https://astral.sh/uv/${UV_VERSION}/install.sh" -o "$instalador" \
        || curl -LsSf "https://github.com/astral-sh/uv/releases/download/${UV_VERSION}/uv-installer.sh" -o "$instalador"; then
        sh "$instalador"
    else
        echo "No se pudo descargar el instalador oficial; se usa pip como alternativa."
        python3 -m pip install --user "uv==${UV_VERSION}"
    fi
    rm -f "$instalador"
    export PATH="$HOME/.local/bin:$PATH"
fi
uv --version

# 2. Asegurar el intérprete de Python indicado en .python-version.
uv python install

# 3. Resolver y descargar las dependencias.
if [ "${1:-}" = "--upgrade" ]; then
    uv lock --upgrade
fi
uv sync --all-groups

# 4. Recordatorio de configuración.
if [ ! -f .env ]; then
    echo "Aviso: copia .env.example como .env y rellena los datos de tu servidor vLLM."
fi