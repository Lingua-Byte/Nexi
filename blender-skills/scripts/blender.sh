#!/usr/bin/env bash
# Roda um script Python dentro do Blender, sem janela, com o módulo `atelie` já disponível.
#   uso: blender.sh cena.py [arquivo.blend] [-- argumentos do script]
#   ex.: blender.sh cena.py
#        blender.sh inspecionar.py modelo.blend
# Acha o Blender em: $BLENDER, PATH, macOS (/Applications), Windows (Git Bash), Snap/Flatpak.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

acha_blender() {
  [ -n "${BLENDER:-}" ] && [ -x "$BLENDER" ] && { echo "$BLENDER"; return; }
  command -v blender 2>/dev/null && return
  for c in /Applications/Blender.app/Contents/MacOS/Blender \
           "$HOME/Applications/Blender.app/Contents/MacOS/Blender" \
           /snap/bin/blender /var/lib/flatpak/exports/bin/org.blender.Blender \
           /c/Program\ Files/Blender\ Foundation/Blender*/blender.exe; do
    [ -x "$c" ] && { echo "$c"; return; }
  done
  return 1
}

B="$(acha_blender)" || {
  echo "Blender não encontrado. Instale (blender.org) ou defina BLENDER=/caminho/do/blender" >&2
  exit 127
}

[ $# -ge 1 ] || { echo "uso: $0 script.py [arquivo.blend] [-- args]" >&2; exit 2; }
SCRIPT="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; shift
BLEND=()
if [ $# -ge 1 ] && [ "$1" != "--" ]; then BLEND=("$1"); shift; fi

# --factory-startup: ignora configurações e add-ons do usuário (resultado igual em qualquer máquina)
# --python-exit-code 1: se o script der erro, o comando falha (o Claude vê e corrige)
exec "$B" --background --factory-startup ${BLEND[@]+"${BLEND[@]}"} --python-exit-code 1 \
  --python-expr "import sys; sys.path.insert(0, r'''$AQUI''')" \
  --python "$SCRIPT" "$@"
