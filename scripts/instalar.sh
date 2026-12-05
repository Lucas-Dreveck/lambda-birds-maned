#!/usr/bin/env bash
# Instala o Maned (maned-run, maned-lint, ...) em ../.tools/maned/bin,
# sem sudo e sem mexer no PATH nem no ~/.bashrc.
#
# Maned NAO roda no Windows nativo (decisao do autor). No Windows:
#     wsl bash scripts/instalar.sh
# Requer Linux x86-64/ARM64 com glibc 2.35+ (Ubuntu 22.04+) ou macOS.
#
# Usa o instalador oficial: a copia em ../../maned/install.sh se existir
# (convertida para fim de linha LF, porque um checkout no Windows pode ter
# CRLF e o `sh` quebra com "set: Illegal option -"), senao baixa do site.
set -eu
cd "$(dirname "$0")/.."
DESTINO="$(cd .. && pwd)/.tools/maned"
LOCAL="../maned/install.sh"
TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT

if [ -f "$LOCAL" ]; then
  tr -d '\r' < "$LOCAL" > "$TMP"
else
  curl -fsSL https://fabianodicheti.github.io/maned/install.sh -o "$TMP"
fi

# Tira do PATH as pastas do Windows (/mnt/...): assim o instalador nao acha o
# `code` do Windows e nao instala a extensao do VS Code sem ninguem pedir.
# (Um PATH fixo como /usr/bin:/bin quebraria no NixOS, onde curl e tar
# ficam em /run/current-system/sw/bin.)
LINUX_PATH="$(printf '%s' "$PATH" | tr ':' '\n' | grep -v '^/mnt/' | paste -sd: -)"
env PATH="$LINUX_PATH" sh "$TMP" --prefix "$DESTINO"
"$DESTINO/bin/maned-run" --version
