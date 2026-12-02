#!/usr/bin/env bash
# Testes automatizados (Maned nao tem framework de teste; este script e ele).
#
#   bash testes.sh            roda tudo
#   bash testes.sh --gravar   regrava as saidas esperadas (use com cuidado!)
#
# Quatro tipos de verificacao:
#   1. Leis: toda saida chamada lei_* tem que ser so 1 ("assert by computing").
#   2. Saida exata: cada src/*.mnd e comparado com esperado/<nome>.out.
#   3. Casos com --in: fatorial e fibonacci para varias entradas.
#   4. Recusas: cada recusas/*.mnd TEM que falhar com a mensagem da linha
#      "# ESPERA:" do proprio arquivo.
# Alem disso, maned-lint nao pode reclamar de nada em src/.
set -u
cd "$(dirname "$0")"
. scripts/comum.sh

GRAVAR=0
[ "${1:-}" = "--gravar" ] && GRAVAR=1

ok=0; falhas=0
passa() { ok=$((ok + 1)); printf '  ok    %s\n' "$1"; }
falha() { falhas=$((falhas + 1)); printf '  FALHA %s\n' "$1"; [ -n "${2:-}" ] && printf '%s\n' "$2" | sed 's/^/        /'; }

echo "Maned: $("$MANED_RUN" --version | head -1)"

echo; echo "1-2. Leis e saidas exatas (src/)"
mkdir -p esperado
for f in src/*.mnd; do
  nome=$(basename "$f" .mnd)
  saida=$("$MANED_RUN" "$f" 2>&1); rc=$?
  if [ $rc -ne 0 ]; then falha "$nome roda" "$saida"; continue; fi
  passa "$nome roda"

  # Leis: linhas "lei_xxx : shape = [1, 1, ...]" ou "lei_xxx : scalar = 1"
  while IFS= read -r linha; do
    lei=${linha%% :*}
    valores=${linha#*= }
    if printf '%s' "$valores" | tr -d '[] ' | tr ',' '\n' | grep -qv '^1$'; then
      falha "$nome: $lei" "$linha"
    else
      passa "$nome: $lei"
    fi
  done < <(printf '%s\n' "$saida" | grep '^lei_')

  if [ $GRAVAR -eq 1 ]; then
    printf '%s\n' "$saida" > "esperado/$nome.out"; passa "$nome: saida gravada"
  elif d=$(diff <(printf '%s\n' "$saida") "esperado/$nome.out" 2>&1); then
    passa "$nome: saida igual a esperado/$nome.out"
  else
    falha "$nome: saida diferente de esperado/$nome.out" "$d"
  fi

  l=$("$MANED_LINT" "$f" 2>&1)
  if [ -z "$l" ]; then passa "$nome: maned-lint limpo"; else falha "$nome: maned-lint" "$l"; fi
done

echo; echo "3. Casos com --in (combustivel e estouro)"
caso() {  # caso <flow> <entrada> <saida> <esperado> <descricao>
  got=$("$MANED_RUN" src/04_recursao.mnd --flow "$1" --in "$2" 2>&1 | grep "^$3 :" | sed 's/.*= //')
  if [ "$got" = "$4" ]; then passa "$5"; else falha "$5" "esperado $4, veio '$got'"; fi
}
caso fatorial n=0  fat 1          "0! = 1 (caso base pela mascara)"
caso fatorial n=1  fat 1          "1! = 1"
caso fatorial n=5  fat 120        "5! = 120"
caso fatorial n=10 fat 3628800    "10! = 3628800"
caso fatorial n=12 fat 479001600  "12! = 479001600 (usa todo o combustivel)"
caso fatorial n=12 resto 0        "12!: resto 0 (combustivel bastou)"
caso fatorial n=14 resto 2        "14!: resto 2 (faltou combustivel, e da para saber)"
caso fatorial_direto n=11 fat 39916800 "direto: 11! = 39916800"
caso fatorial_direto n=12 fat 0   "direto: 12! com @unroll(12) da 0 (precisa de n+1 copias)"
caso fibonacci k=0  fib 0         "fib(0) = 0"
caso fibonacci k=1  fib 1         "fib(1) = 1"
caso fibonacci k=10 fib 55        "fib(10) = 55"
caso fibonacci k=30 fib 832040    "fib(30) = 832040"
caso fibonacci k=31 fib 832040    "fib(31) devolve fib(30) em silencio (@unroll(30))"
caso fibonacci k=31 sobra 1       "fib(31): sobra 1 denuncia o erro"
caso sem_combustivel n=6 acumulador_curto 120 "@unroll(3), acumulador: 6!=120?? (errado)"
caso sem_combustivel n=6 direto_curto 360     "@unroll(3), direto: 6!=360?? (= Python do grupo)"
caso guia h=2x1:0,1 p "[5, 1]"    "exemplo do guia: W^5 h = [5, 1]"

if "$MANED_RUN" src/04_recursao.mnd --flow fatorial --in n=13 --trap-overflow >/dev/null 2>&1; then
  falha "13! com --trap-overflow deveria falhar (nao cabe em int32)"
else
  passa "13! com --trap-overflow: estouro detectado"
fi

echo; echo "4. Recusas (cada programa TEM que ser rejeitado)"
for f in recusas/*.mnd; do
  nome=$(basename "$f" .mnd)
  espera=$(head -1 "$f" | sed 's/^# ESPERA: //')
  saida=$("$MANED_RUN" "$f" 2>&1); rc=$?
  if [ $rc -eq 0 ]; then
    falha "$nome: deveria ser recusado e rodou" "$saida"
  elif printf '%s' "$saida" | grep -qF "$espera"; then
    passa "$nome: recusado ($espera)"
  else
    falha "$nome: recusado, mas com outra mensagem" "$saida"
  fi
done

echo
echo "$ok ok, $falhas falha(s)"
[ $falhas -eq 0 ]
