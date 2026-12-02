# Funcoes compartilhadas por demo.sh e testes.sh (carregado com `.`).
# Acha o maned-run: $MANED_BIN, depois o PATH, depois a instalacao local
# feita por scripts/instalar.sh (../.tools/maned/bin).

RAIZ="$(cd "$(dirname "$0")" && pwd)"

if [ -n "${MANED_BIN:-}" ]; then
  :
elif command -v maned-run >/dev/null 2>&1; then
  MANED_BIN="$(dirname "$(command -v maned-run)")"
elif [ -x "$RAIZ/../.tools/maned/bin/maned-run" ]; then
  MANED_BIN="$RAIZ/../.tools/maned/bin"
else
  echo "maned-run nao encontrado. Rode: bash scripts/instalar.sh" >&2
  exit 2
fi

MANED_RUN="$MANED_BIN/maned-run"
MANED_LINT="$MANED_BIN/maned-lint"
