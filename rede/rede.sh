#!/usr/bin/env bash
# rede.sh - conecta nos workers Bark e roda os programas desta pasta.
#
#   bash rede/rede.sh status      diagnostico: rede do WSL, descoberta, /api/status
#   bash rede/rede.sh ola         primeiro contato: um passaro em cada worker
#   bash rede/rede.sh parede      as duas paredes de um job (TEM que recusar)
#   bash rede/rede.sh armadilha   o literal que quebra no worker (TEM que falhar)
#   bash rede/rede.sh collatz     o programa principal
#   bash rede/rede.sh tudo        ola, parede, armadilha e collatz
#
# Configuracao: rede/rede.env (copie de rede/rede.env.exemplo). Sem ele, os
# dois workers sao "local": o bark-vm, o worker simulado que vem com o Maned.
# Senha vazia num worker de verdade -> o script pergunta (nao fica salva).
#
# No Windows:  wsl bash rede/rede.sh status
set -u
cd "$(dirname "$0")/.."

# --- acha o maned-run (mesma ordem de scripts/comum.sh) ---------------------
if [ -n "${MANED_BIN:-}" ]; then :
elif command -v maned-run >/dev/null 2>&1; then MANED_BIN="$(dirname "$(command -v maned-run)")"
elif [ -x ../.tools/maned/bin/maned-run ]; then MANED_BIN="$(cd ../.tools/maned/bin && pwd)"
else echo "maned-run nao encontrado. Rode: bash scripts/instalar.sh" >&2; exit 2
fi
export PATH="$MANED_BIN:$PATH"      # o bark-vm (fallback/local) mora na mesma pasta

B=$'\e[1m'; D=$'\e[2m'; G=$'\e[32m'; Y=$'\e[33m'; RD=$'\e[31m'; R=$'\e[0m'
ok()    { printf '%s  ok%s  %s\n' "$G" "$R" "$*"; }
aviso() { printf '%s  !!%s  %s\n' "$Y" "$R" "$*"; }
erro()  { printf '%s  XX%s  %s\n' "$RD" "$R" "$*"; }
titulo(){ printf '\n%s== %s%s\n' "$B" "$*" "$R"; }

# --- configuracao ------------------------------------------------------------
# Uma senha ja exportada no terminal vale mais que a linha vazia do rede.env.
_p1="${W1_PASS:-}"; _p2="${W2_PASS:-}"
if [ -f rede/rede.env ]; then set -a; . rede/rede.env; set +a; fi
W1_PASS="${W1_PASS:-$_p1}"; W2_PASS="${W2_PASS:-$_p2}"
export W1_HOST="${W1_HOST:-local}" W2_HOST="${W2_HOST:-local}"
export W1_USER="${W1_USER:-}" W1_PASS W2_USER="${W2_USER:-}" W2_PASS

pede_senha() {   # pede_senha 1|2
  local h="W$1_HOST" u="W$1_USER" p="W$1_PASS"
  [ "${!h}" = local ] && return
  [ -n "${!u}" ] || { read -rp "usuario do worker $1 (${!h}): " "$u"; export "$u"; }
  [ -n "${!p}" ] || { read -rsp "senha do worker $1 (${!h}): " "$p"; echo; export "$p"; }
}

remoto() { [ "$W1_HOST" != local ] || [ "$W2_HOST" != local ]; }

# Sem isto, um worker que nao responde e substituido EM SILENCIO pelo bark-vm
# local (so aparece um "notice"), e voce acha que rodou no hardware.
FLAGS=()
remoto && FLAGS+=(--no-vm-fallback)

# --- status ------------------------------------------------------------------
status_worker() {   # status_worker N HOST
  local n=$1 h=$2 json
  if [ "$h" = local ]; then ok "w$n = local (bark-vm simulado, ABI v2, 4096 registradores)"; return; fi
  if ! command -v curl >/dev/null 2>&1; then aviso "sem curl: pulando /api/status de $h"; return; fi
  if ! json=$(curl -s --max-time 3 "http://$h:4780/api/status"); then
    erro "w$n = $h: sem resposta em http://$h:4780/api/status"
    echo "       confira o IP na tela do worker, se o cabo/rede e a mesma, e o firewall"
    return 1
  fi
  campo() { printf '%s' "$json" | grep -o "\"$1\":[^,}]*" | head -1 | cut -d: -f2- | tr -d '"'; }
  ok "w$n = $h: alias=$(campo alias) kind=$(campo kind) proto=$(campo proto) ir=$(campo ir)"
  echo "       rf_slots=$(campo rf_slots)  max_payload=$(campo max_payload)  jobs=$(campo jobs_running)/$(campo jobs_capacity)  uptime=$(campo uptime_s)s"
  echo "       ops: $(printf '%s' "$json" | grep -o '"ops":\[[^]]*\]' | cut -c8- | tr -d '"[]' | cut -c1-150)..."
}

rf_slots_de() {     # imprime rf_slots do worker; falha se ele nao responde
  local h=$1 json
  [ "$h" = local ] && { echo 4096; return; }
  command -v curl >/dev/null 2>&1 || { echo 4096; return; }   # sem curl: deixa o maned-run decidir
  json=$(curl -s --max-time 3 "http://$h:4780/api/status") || return 1
  # worker antigo sem o campo: ABI v1, 256 registradores (o maned-run assume o mesmo)
  printf '%s' "$json" | grep -o '"rf_slots":[0-9]*' | cut -d: -f2 | grep . || echo 256
}

cmd_status() {
  titulo "maned"
  ok "$(maned-run --version | head -1)  ($MANED_BIN)"

  titulo "rede deste computador"
  if grep -qi microsoft /proc/version 2>/dev/null; then
    local ip; ip=$(ip -4 -o addr show 2>/dev/null | awk '$2 != "lo" {print $4; exit}')
    case "$ip" in
      172.*) aviso "WSL em modo NAT (IP $ip): a descoberta automatica (broadcast UDP 4781)"
             echo "       NAO chega na rede do professor. Ou use o IP direto (W1_HOST=...), ou"
             echo "       ative o modo espelhado: veja 'WSL' em rede/README.md." ;;
      *)     ok "WSL com IP $ip (modo espelhado ou bridge): a descoberta deve funcionar" ;;
    esac
  else
    ok "Linux/macOS nativo"
  fi

  titulo "descoberta automatica (maned-run devices)"
  local probes=()
  [ "$W1_HOST" != local ] && probes+=(--probe "$W1_HOST:4780")
  [ "$W2_HOST" != local ] && probes+=(--probe "$W2_HOST:4780")
  maned-run devices --timeout 1500 "${probes[@]}" 2>&1 | sed 's/^/       /'

  titulo "workers configurados (rede/rede.env)"
  [ -f rede/rede.env ] || aviso "sem rede/rede.env: usando os dois como 'local'"
  status_worker 1 "$W1_HOST"
  status_worker 2 "$W2_HOST"
}

# --- execucao ----------------------------------------------------------------
roda() {   # roda arquivo [args...]
  printf '%s$ maned-run %s%s\n' "$D" "$*" "$R"
  maned-run "$@" "${FLAGS[@]}" 2>&1 | tr -d '\r'
}

espera_recusa() {   # espera_recusa "trecho esperado" arquivo [args...]
  local esperado=$1; shift
  local saida; saida=$(roda "$@")
  printf '%s\n' "$saida" | fold -s -w 110 | sed 's/^/   /'
  if printf '%s' "$saida" | grep -q -- "$esperado"; then ok "recusado como esperado"
  else erro "esperava uma recusa contendo: $esperado"; return 1; fi
}

espera_pass() {     # espera_pass arquivo [args...]
  local saida; saida=$(roda "$@" --verify)
  printf '%s\n' "$saida" | sed 's/^/   /'
  if printf '%s' "$saida" | grep -q "fallback"; then
    erro "rodou no bark-vm local, NAO no worker"; return 1
  elif printf '%s' "$saida" | grep -q "verify: PASS"; then
    ok "o resultado que voltou da rede e identico ao local (bit a bit)"
  else
    erro "sem verify: PASS"; return 1
  fi
}

cmd_ola()       { titulo "ola: um passaro em cada worker"; pede_senha 1; pede_senha 2; espera_pass rede/00_ola.mnd; }
cmd_parede()    { titulo "parede: registradores e memoria (tem que recusar)"; pede_senha 1; pede_senha 2
                  espera_recusa "register file\|ARENA" rede/01_parede.mnd; }
cmd_armadilha() { titulo "armadilha: literal dentro de flow roteado (tem que falhar)"; pede_senha 1
                  espera_recusa "SHAPE_MISMATCH" rede/03_armadilha.mnd; }

cmd_collatz() {
  titulo "collatz: 31 recordistas, 2 workers, recursao cortada em jobs"
  pede_senha 1; pede_senha 2
  local r1 r2 rf k e
  r1=$(rf_slots_de "$W1_HOST") || { erro "w1 ($W1_HOST) nao responde. Rode: bash rede/rede.sh status"; return 1; }
  r2=$(rf_slots_de "$W2_HOST") || { erro "w2 ($W2_HOST) nao responde. Rode: bash rede/rede.sh status"; return 1; }
  rf=$(( r1 < r2 ? r1 : r2 ))
  k=$(( (rf - 2) / 19 )); [ "$k" -gt 200 ] && k=200
  if [ "$k" -lt 1 ]; then erro "rf_slots=$rf: nao cabe nem um passo por job"; return 1; fi
  if [ "$k" -eq 200 ]; then
    ok "rf_slots=$rf: 200 passos por job, 2 etapas (rede/02_collatz.mnd)"
    espera_pass rede/02_collatz.mnd
  else
    e=$(( (307 + k - 1) / k ))
    aviso "rf_slots=$rf (worker ABI v1?): so cabem $k passos por job -> $e etapas, $((2 * e)) jobs"
    local tmp; tmp=$(mktemp --suffix=.mnd); trap 'rm -f "$tmp"' RETURN
    bash rede/gerar_collatz.sh "$k" "$e" > "$tmp"
    espera_pass "$tmp"
  fi
}

case "${1:-}" in
  status)    cmd_status ;;
  ola)       cmd_ola ;;
  parede)    cmd_parede ;;
  armadilha) cmd_armadilha ;;
  collatz)   cmd_collatz ;;
  tudo)      cmd_ola; cmd_parede; cmd_armadilha; cmd_collatz ;;
  *)         sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
