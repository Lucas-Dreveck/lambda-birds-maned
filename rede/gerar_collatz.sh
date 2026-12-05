#!/usr/bin/env bash
# Gera uma variante de 02_collatz.mnd com K passos por job e E etapas.
#
#   bash rede/gerar_collatz.sh K E > variante.mnd
#
# Para que serve: o 02_collatz.mnd usa 200 passos por job, o que exige um
# worker ABI v2 (rf_slots = 4096). Um worker mais antigo (ABI v1) tem 256
# registradores e aguenta so ~13 passos por job; ai a mesma recursao vira uma
# corrente de ~25 jobs. O rede.sh chama este gerador sozinho quando precisa.
#
# Conta: cada passo custa 19 valores (+2 fixos), entao K <= (rf_slots - 2) / 19.
# E etapas precisam somar >= 307 passos (o pior caso, n = 26623).
# Etapa impar: lote a no w1, lote b no w2. Etapa par: trocam.
set -eu
K=${1:?uso: gerar_collatz.sh K E}
E=${2:?uso: gerar_collatz.sh K E}
[ "$K" -ge 1 ] && [ "$K" -le 256 ] || { echo "K precisa estar entre 1 e 256 (limite do @unroll)" >&2; exit 2; }
[ $((K * E)) -ge 307 ] || echo "aviso: $K x $E = $((K * E)) passos < 307; vai sobrar pendente (de proposito?)" >&2

cat <<M
# Gerado por: bash rede/gerar_collatz.sh $K $E
# $E etapas de $K passos = $((K * E)) passos de combustivel. Versao comentada: 02_collatz.mnd
mnd::quantmax=32767;
mnd::quantmin=-32768;
mnd::quantres=0;

in::a = [1, 3, 7, 18, 27, 73, 129, 231, 327, 703, 1161, 2463, 3711, 10971, 17647, 26623];
in::b = [2, 6, 9, 25, 54, 97, 171, 313, 649, 871, 2223, 2919, 6171, 13255, 23529];

device::w1 { host = env("W1_HOST"); port = 4780; user = env("W1_USER"); pass = env("W1_PASS"); }
device::w2 { host = env("W2_HOST"); port = 4780; user = env("W2_USER"); pass = env("W2_PASS"); }

calc::lambda_flow escolhe(c, a, b) {
    c a elemwise_mul ramo_k =
    c not b elemwise_mul ramo_ki =
    ramo_k ramo_ki elemwise_add r =
} return r;

@unroll($K)
calc::lambda_flow passo(n, passos) {
    n n elemwise_sub not um =
    um um elemwise_add dois =
    n um > ativo =
    n dois elemwise_div metade =
    metade dois elemwise_mul n == par =
    n dois elemwise_mul n elemwise_add um elemwise_add tres_n_mais_1 =
    par metade tres_n_mais_1 escolhe prox =
    ativo prox n escolhe n2 =
    passos ativo elemwise_add passos2 =
    n2 passos2 passo n3, passos3 =
} return n3, passos3;

calc::lambda_flow etapa1_a(a) @device(w1) {
    a a elemwise_sub zero =
    a zero passo a1, pa1 =
} return a1, pa1;

calc::lambda_flow etapa1_b(b) @device(w2) {
    b b elemwise_sub zero =
    b zero passo b1, pb1 =
} return b1, pb1;
M

for ((i = 2; i <= E; i++)); do
  p=$((i - 1))
  if [ $((i % 2)) -eq 0 ]; then wa=w2; wb=w1; else wa=w1; wb=w2; fi
  cat <<M

calc::lambda_flow etapa${i}_a(a$p, pa$p) @device($wa) {
    a$p pa$p passo a$i, pa$i =
} return a$i, pa$i;

calc::lambda_flow etapa${i}_b(b$p, pb$p) @device($wb) {
    b$p pb$p passo b$i, pb$i =
} return b$i, pb$i;
M
done

cat <<M

calc::lambda_flow resumo(a1, b1, a$E, pa$E, b$E, pb$E) {
    a1 1 > tensor_sum b1 1 > tensor_sum add pendentes_etapa1 =
    a$E 1 > tensor_sum b$E 1 > tensor_sum add pendentes_final =
    pa$E tensor_max max_a =
    pb$E tensor_max max_b =
    max_a max_b > max_a max_b escolhe max_passos =
    pa$E tensor_sum pb$E tensor_sum add total_passos =
} return pendentes_etapa1, pendentes_final, max_passos, total_passos;
M
