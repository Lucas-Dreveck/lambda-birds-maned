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

# PATH minimo: impede o instalador de achar o `code` do Windows via WSL e
# instalar a extensao do VS Code sem ninguem pedir.
# /run/current-system/sw/bin: onde ficam uname, tar etc. no NixOS.
env PATH=/usr/bin:/bin:/run/current-system/sw/bin sh "$TMP" --prefix "$DESTINO"
"$DESTINO/bin/maned-run" --version
