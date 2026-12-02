#!/usr/bin/env bash
# Demo ao vivo: para cada passo, mostra o codigo Maned e roda de verdade.
#
#   bash demo.sh              tudo em sequencia
#   bash demo.sh --pausa      espera Enter entre as secoes (apresentacao)
#   bash demo.sh --secao 5    so uma secao (1 a 6)
#
# No Windows:  wsl bash demo.sh --pausa
set -u
cd "$(dirname "$0")"
. scripts/comum.sh

PAUSA=0; SO=""
while [ $# -gt 0 ]; do
  case "$1" in
    --pausa) PAUSA=1 ;;
    --secao) SO="$2"; shift ;;
    *) echo "opcao desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

B=$'\e[1m'; D=$'\e[2m'; C=$'\e[36m'; Y=$'\e[33m'; R=$'\e[0m'
LINHA="════════════════════════════════════════════════════════════════════════"

titulo() { printf '\n%s%s\n %s\n%s%s\n' "$B" "$LINHA" "$1" "$LINHA" "$R"; }
nota()   { printf '%s   # %s%s\n' "$D" "$1" "$R"; }

# codigo <arquivo> <flow>: imprime a definicao do flow, sem os comentarios longos
codigo() {
  printf '%s' "$C"
  awk -v alvo="calc::lambda_flow $2(" '
    index($0, alvo) == 1 { dentro = 1 }
    dentro { print "   " $0; if ($0 ~ /^} return/) fim = 1; if (fim && $0 ~ /;[ \t]*$/) exit }
  ' "$1"
  printf '%s' "$R"
}

# roda <arquivo> <flow> [--in ...]: executa e destaca a saida
roda() {
  local f=$1 flow=$2; shift 2
  printf '%s   $ maned-run %s --flow %s %s%s\n' "$D" "$f" "$flow" "$*" "$R"
  "$MANED_RUN" "$f" --flow "$flow" "$@" 2>&1 | grep -v "^flow '" | sed "s/^/   $Y→$R /"
}

secao_1() {
  titulo "1. Postfix É lógica combinatória: os pássaros são operações de pilha"
  nota "I = x   K = x y drop   KI = x y swap drop   W = x dup f"
  nota "C = x y swap f   B = x g f   T = x f   S = x dup g f (derivação nossa)"
  codigo src/01_passaros.mnd passaros
  roda   src/01_passaros.mnd passaros
  nota "c_antes e c_depois são opostos: é o Cardinal fazendo seu único trabalho"
}

secao_2() {
  titulo "2. Verificando as leis sem comparar funções: 'assert by computing'"
  nota "== devolve máscara 0/1. Tudo 1 = a lei vale para estas entradas."
  codigo src/01_passaros.mnd leis
  roda   src/01_passaros.mnd leis
  nota "E as operações de pilha, com a = 100, b = 20, c = 3 (tabela do guia):"
  roda   src/01_passaros.mnd pilha
}

secao_3() {
  titulo "3. Booleanos de Church: TRUE = K = 1, FALSE = KI = 0"
  nota "IF c a b = c a b  →  escolhe(c, a, b) = c*a + (1-c)*b"
  codigo src/02_booleanos.mnd escolhe
  codigo src/02_booleanos.mnd tabela_verdade
  roda   src/02_booleanos.mnd tabela_verdade
  nota "Trocar K por KI (um swap, o Cardinal) troca max por min:"
  codigo src/02_booleanos.mnd if_de_church
  roda   src/02_booleanos.mnd if_de_church
}

secao_4() {
  titulo "4. Numerais de Church: o número n É o repeat(n) / @unroll(n)"
  codigo src/03_numerais.mnd tres
  codigo src/03_numerais.mnd dois_vezes_tres
  codigo src/03_numerais.mnd numerais
  roda   src/03_numerais.mnd numerais
  nota "As leis valem para qualquer x. Com x = 10:"
  roda   src/03_numerais.mnd leis --in x=10
}

secao_6() {
  titulo "6. Recursão sem Y: @unroll(n) + máscara = ponto fixo com combustível"
  nota "O exemplo do guia: o n do @unroll aparece na resposta."
  roda   src/04_recursao.mnd guia
  codigo src/04_recursao.mnd fat_passo
  roda   src/04_recursao.mnd fatorial --in n=6
  roda   src/04_recursao.mnd fibonacci --in k=20
  nota "Combustível insuficiente: @unroll(3) para 6! - errado, sem erro:"
  roda   src/04_recursao.mnd sem_combustivel --in n=6
  nota "acumulador 120 (e 'falta = 3' denuncia); direto 360 (= Python do grupo)"
  nota "13! não cabe em int32: dá a volta (mod 2^32), contrato documentado da linguagem."
  nota "O quantmax do preâmbulo limita ENTRADAS, não as contas. Só --trap-overflow pega:"
  roda   src/04_recursao.mnd fatorial --in n=13
  roda   src/04_recursao.mnd fatorial --in n=13 --trap-overflow
}

secao_5() {
  titulo "5. O que o Maned recusa, e por quê"
  for f in recusas/*.mnd; do
    printf '\n%s   %s%s\n' "$B" "$(basename "$f" .mnd)" "$R"
    grep '^#' "$f" | sed 1d | sed "s/^/$D   /;s/$/$R/"
    grep '^    ' "$f" | sed "s/^/$C   /;s/$/$R/"
    "$MANED_RUN" "$f" 2>&1 | head -1 | cut -c1-110 | sed "s/^/   $Y→$R /"
  done
}

SECOES=(secao_1 secao_2 secao_3 secao_4 secao_5 secao_6)
if [ -n "$SO" ]; then
  "${SECOES[$((SO - 1))]}"
else
  for i in "${!SECOES[@]}"; do
    "${SECOES[$i]}"
    if [ $PAUSA -eq 1 ] && [ "$i" -lt $((${#SECOES[@]} - 1)) ]; then
      read -r -p $'\n   [Enter] próxima seção '
    fi
  done
fi
echo
