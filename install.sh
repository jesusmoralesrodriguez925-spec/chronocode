#!/usr/bin/env bash
# Instalador de ChronoCode para Termux.
# Uso: bash install.sh
# No ejecuta nada sin mostrarlo antes. Pide confirmación para instalar paquetes.
set -euo pipefail

REPO="https://github.com/jesusmoralesrodriguez925-spec/chronocode.git"
DESTINO="$HOME/chronocode"
ALIAS_LINEA="alias chronocode='python3 $DESTINO/chronocode.py'"

echo "== ChronoCode: instalación en Termux =="

# 1) Comprobar que estamos en Termux
if [ -z "${PREFIX:-}" ] || [[ "$PREFIX" != *com.termux* ]]; then
    echo "Este instalador es para Termux (Android). Saliendo sin cambios."
    exit 1
fi

# 2) Paquetes que faltan
necesarios=(python git bc less)
faltan=()
for p in "${necesarios[@]}"; do
    command -v "$p" >/dev/null 2>&1 || faltan+=("$p")
done
if [ "${#faltan[@]}" -gt 0 ]; then
    echo "Faltan estos paquetes: ${faltan[*]}"
    read -r -p "¿Instalarlos con pkg? [s/N]: " resp
    if [[ "$resp" =~ ^[sS]$ ]]; then
        pkg install -y "${faltan[@]}"
    else
        echo "Cancelado: sin paquetes no se puede continuar."
        exit 1
    fi
else
    echo "Paquetes: todos están instalados."
fi

# 3) Clonar o actualizar el repo
if [ -d "$DESTINO/.git" ]; then
    echo "Actualizando $DESTINO..."
    git -C "$DESTINO" pull --ff-only
else
    echo "Descargando ChronoCode en $DESTINO..."
    for intento in 1 2 3; do
        if git clone --depth 1 "$REPO" "$DESTINO"; then
            break
        fi
        rm -rf "$DESTINO"
        echo "La descarga falló (intento $intento de 3). Reintentando en 5 s..."
        sleep 5
        if [ "$intento" -eq 3 ]; then
            echo "No se pudo descargar ChronoCode. Revisa tu conexión e inténtalo de nuevo."
            exit 1
        fi
    done
fi

# 4) Dependencias de Python
echo "Instalando dependencias de Python..."
pip install -r "$DESTINO/requirements.txt"

# 5) Comando 'chronocode' (sin duplicar el alias)
if ! grep -qF "$ALIAS_LINEA" "$HOME/.bashrc" 2>/dev/null; then
    echo "$ALIAS_LINEA" >> "$HOME/.bashrc"
    echo "Comando 'chronocode' añadido a ~/.bashrc."
else
    echo "El comando 'chronocode' ya estaba configurado."
fi

echo ""
echo "Listo. Abre una sesión nueva de Termux, o ejecuta: source ~/.bashrc"
echo "Luego escribe: chronocode"
echo "La primera vez te pedirá tu API Key y la guardará en tu teléfono."
