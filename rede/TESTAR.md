# Roteiro para testar na rede do professor

A versão curta, para seguir no dia. O porquê de cada passo está no
[README.md](README.md) desta pasta.

## Em casa, antes do dia

1. Rode tudo sem rede, com o worker simulado (`bark-vm`):

   ```bash
   wsl bash rede/rede.sh tudo
   ```

   Tem que aparecer `ok` nas quatro partes (`ola`, `parede`, `armadilha`,
   `collatz`). Se algo falhar aqui, o problema é a instalação, não a rede:
   rode `bash scripts/instalar.sh` de novo.

2. (Opcional, Windows 11) Ligue o modo espelhado do WSL, para a descoberta
   automática funcionar. Crie `C:\Users\<você>\.wslconfig` com:

   ```ini
   [wsl2]
   networkingMode=mirrored
   ```

   Depois rode `wsl --shutdown` no PowerShell. Sem isso tudo funciona do mesmo
   jeito, desde que você use o IP de cada worker.

## No laboratório

1. **Anote os dados dos dois workers.** Na tela de cada um aparecem o `alias`
   e o `ip`. Peça ao professor o **usuário** e a **senha**.

2. **Conecte-se à mesma rede** dos workers (cabo ou Wi-Fi do mesmo roteador).

3. **Abra um terminal WSL na pasta do projeto** e deixe ele aberto até o fim:

   ```bash
   wsl
   cd /mnt/<disco>/<caminho>/lambda-birds-maned
   ```

4. **Configure:**

   ```bash
   cp rede/rede.env.exemplo rede/rede.env
   nano rede/rede.env        # preencha W1_HOST, W1_USER, W2_HOST, W2_USER
   ```

   Deixe as senhas vazias: o script pergunta a cada comando e não grava. Para
   não digitar toda vez, guarde as senhas só neste terminal (somem quando ele
   fecha):

   ```bash
   read -rsp "senha w1: " W1_PASS; echo; read -rsp "senha w2: " W2_PASS; echo
   export W1_PASS W2_PASS
   ```

5. **Diagnóstico:**

   ```bash
   bash rede/rede.sh status
   ```

   Tem que aparecer uma linha `ok  w1 = <ip>: alias=...` para cada worker. Se
   aparecer `sem resposta`, veja [Se der errado](#se-der-errado) antes de
   seguir.

6. **Primeiro job:**

   ```bash
   bash rede/rede.sh ola
   ```

   Tem que terminar com `verify: PASS` e
   `ok  o resultado que voltou da rede e identico ao local (bit a bit)`.

7. **O resto:**

   ```bash
   bash rede/rede.sh tudo
   ```

## O que é sucesso

| Comando | Resultado certo |
|---|---|
| `status` | uma linha `ok` com `alias=` para cada worker |
| `ola` | `verify: PASS` |
| `parede` | `ok  recusado como esperado` (**tem** que ser recusado) |
| `armadilha` | `ok  recusado como esperado` (**tem** que falhar no worker) |
| `collatz` | `pendentes_etapa1 = 9`, `pendentes_etapa2 = 0`, `max_passos = 307`, `total_passos = 4380`, `verify: PASS` |

Dois avisos que **não** são erro:

- `!!  rf_slots=256 (worker ABI v1?) ...` no `collatz`: o worker é de uma
  versão antiga. O script divide o Collatz em mais jobs sozinho, e o resultado
  final tem que ser o mesmo.
- Demora maior que em casa: o worker roda um job por vez, e jobs de outros
  grupos entram na fila.

Um resultado que **é** erro, mesmo parecendo certo:

- `XX  rodou no bark-vm local, NAO no worker`: o worker não respondeu e o
  Maned usou o simulado. O cálculo bate, mas não rodou no hardware do
  professor.

## Anote para o relatório

| | w1 | w2 |
|---|---|---|
| alias / ip | | |
| `rf_slots` (do `status`) | | |
| `jobs` (do `status`) | | |
| `ola` deu `verify: PASS`? | | |
| `collatz`: passos por job (linha `ok rf_slots=...`) | | |
| `collatz` deu `verify: PASS`? | | |

## Se der errado

Rode sempre `bash rede/rede.sh status` primeiro.

| O que aparece | O que fazer |
|---|---|
| `sem resposta em http://<ip>:4780/api/status` | confira o IP na tela do worker e se você está na mesma rede |
| `no devices found` na descoberta | normal no WSL em modo NAT; com o IP no `rede.env`, o resto funciona |
| `401` ou autenticação recusada | usuário ou senha errados: confira com o professor |
| `maned-run nao encontrado` | `bash scripts/instalar.sh` |

## No fim

O `rede/rede.env` tem os IPs e usuários do laboratório. O git já ignora esse
arquivo, então ele não vai para o repositório; apague se o computador não for
seu.
