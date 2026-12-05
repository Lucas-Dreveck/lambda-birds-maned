# Lambda na rede: levando o Maned ao limite nos workers Bark

Continuação do trabalho principal. Lá mostramos que o Maned troca o Y por
`@unroll(n)`, um ponto fixo com combustível, porque é uma linguagem **total**:
todo programa termina, e o custo é conhecido antes de rodar. Aqui levamos essa
ideia para onde o Maned foi pensado para rodar: **workers Bark**, máquinas que
só executam programas Maned e devolvem o resultado igual, bit a bit, em qualquer
lugar.

A pergunta é: **até onde dá para empurrar uma recursão quando ela tem que
virar um job de tamanho fixo numa máquina remota?** A resposta tem números
exatos, e todos foram medidos (ver [O que descobrimos](#o-que-descobrimos-o-extremo)).

## A rede em um minuto

```text
seu computador (coordenador)                 workers Bark (w1, w2)
────────────────────────────                 ─────────────────────
maned-run programa.mnd                       máquina x86 sem sistema
  compila cada flow com @device(w1)   ──►    operacional: só executa
  manda como um "job" por HTTP (4780)        jobs Maned
  recebe o resultado                  ◄──    e devolve o resultado
  --verify: refaz tudo local e compara
```

- **Coordenador**: quem roda o `maned-run`. É o seu computador. Os workers
  nunca conversam entre si: tudo passa pelo coordenador.
- **Worker**: uma máquina com Bark. Tem um **alias** (nome), um **IP**, um
  **usuário** e uma **senha**, e mostra tudo isso na tela (menos a senha).
- **`device::w1 { host = ...; }`** dá um apelido para um worker dentro do
  programa. **`@device(w1)`** num flow manda aquele flow rodar lá.
- **Porta 4780 (TCP)**: por onde vão os jobs. **Porta 4781 (UDP)**: a
  descoberta automática (`maned-run devices`), que só funciona na mesma rede
  local.
- **`--verify`**: roda o programa nos workers **e** no seu computador, e
  compara cada número. `verify: PASS` quer dizer "a rede devolveu exatamente
  o que devia".
- **`bark-vm`**: um worker simulado que vem junto com o Maned. Com
  `host = "local"` tudo roda sem rede nenhuma, com o mesmo núcleo de cálculo
  do worker de verdade. Bom para ensaiar.

## Passo a passo para conectar

> No dia do teste, use o roteiro curto: [TESTAR.md](TESTAR.md). Esta seção
> explica o porquê de cada passo.

### 0. Antes de tudo, sem rede

Tudo aqui funciona sem configurar nada, usando o `bark-vm` nos dois papéis:

```bash
wsl bash rede/rede.sh tudo
```

Se isso passar, o Maned está certo e qualquer problema depois é **de rede**,
não do código.

### 1. Pegue os dados de cada worker

Na tela de cada worker do professor aparecem o `alias` e o `ip` (por exemplo
`rex` e `10.0.0.21`). Peça ao professor o **usuário** e a **senha**. A tela
também mostra `status READY` (livre) ou `SERVING (n)` (ocupado).

### 2. Esteja na mesma rede

O seu computador precisa estar na mesma rede local dos workers. Os workers
usam cabo, mas o seu notebook pode estar no Wi-Fi do mesmo roteador.

### 3. O detalhe do WSL (importante)

Por padrão o WSL fica atrás de uma rede própria (modo **NAT**, IP `172.x`).
Nesse modo:

- **funciona** falar com um worker pelo IP (`W1_HOST=10.0.0.21`);
- **não funciona** a descoberta automática (`maned-run devices` responde
  `no devices found`), porque o broadcast não sai do WSL.

Isso basta para rodar tudo, desde que você saiba os IPs. Para a descoberta
funcionar também, ligue o **modo espelhado** (Windows 11). Crie o arquivo
`C:\Users\<você>\.wslconfig` com:

```ini
[wsl2]
networkingMode=mirrored
```

Depois, no PowerShell, rode `wsl --shutdown` e abra o WSL de novo. O
`rede.sh status` mostra em qual modo você está.

### 4. Configure

```bash
cp rede/rede.env.exemplo rede/rede.env      # o git ignora este arquivo
```

Preencha `W1_HOST`, `W1_USER`, `W2_HOST` e `W2_USER`. Deixe as senhas vazias:
o script pergunta na hora e não grava. Pode misturar, por exemplo
`W2_HOST=local` para testar só com um worker de verdade.

### 5. Diagnóstico

```bash
wsl bash rede/rede.sh status
```

O que olhar na saída de cada worker:

| Campo | O que é | Por que importa aqui |
|---|---|---|
| `alias` | o nome do worker | confere se é a máquina certa |
| `rf_slots` | registradores por job | **4096** (ABI v2) ou **256** (ABI v1, antigo). Define quantos passos de recursão cabem num job |
| `max_payload` | maior pedido aceito | limite de dados por job |
| `jobs` | ocupados/capacidade | outro grupo usando o worker? os jobs entram na fila |
| `ops` | operações que ele sabe fazer | um flow com operação fora da lista é recusado antes de sair |

### 6. Primeiro job e depois o resto

```bash
wsl bash rede/rede.sh ola       # tem que terminar com verify: PASS
wsl bash rede/rede.sh tudo
```

Quando há worker de verdade configurado, o script usa `--no-vm-fallback`. Sem
essa opção, um worker que não responde é **trocado em silêncio pelo
`bark-vm` local** (só aparece um `notice`, e o `verify: PASS` continua
aparecendo). Ou seja, daria para achar que rodou no hardware do professor sem
ter rodado.

## Os programas

| Arquivo | Comando | O que mostra |
|---|---|---|
| [00_ola.mnd](00_ola.mnd) | `ola` | K e KI no w1, IF de Church no w2. O "olá mundo" da rede |
| [01_parede.mnd](01_parede.mnd) | `parede` | **Tem que ser recusado.** As duas paredes de um job: registradores (da linguagem) e memória (do worker) |
| [02_collatz.mnd](02_collatz.mnd) | `collatz` | **O principal.** Uma recursão que ninguém sabe provar que termina, cortada em jobs e dividida entre os dois workers |
| [03_armadilha.mnd](03_armadilha.mnd) | `armadilha` | **Tem que falhar.** Um número literal que funciona local e quebra no worker |
| [gerar_collatz.sh](gerar_collatz.sh) | (automático) | Refaz o Collatz para workers antigos (256 registradores): ~13 passos por job, 48 jobs |

### O principal: Collatz

A regra é: se n é par, n/2; se é ímpar, 3n+1; repita até chegar em 1. A
**conjectura de Collatz** diz que todo n chega em 1, mas **ninguém provou**.
Em Python, um `while n > 1` resolve, e ninguém sabe garantir que termina. Em
Maned, esse laço nem pode ser escrito: é o mesmo motivo de não existir o Y.
Então a recursão ganha combustível (`@unroll`) e uma máscara de Church
(`ativo`), exatamente como o fatorial do trabalho.

Os dados são os 31 **recordistas** até 32767 (cada um demora mais que todos
os menores; o pior, 26623, leva 307 passos), divididos em dois lotes:

```text
              w1                     w2
etapa 1   lote a, 200 passos     lote b, 200 passos     (em paralelo)
              │        ╲       ╱        │
              │          ╲   ╱          │   o estado (n, passos) volta ao
              │           ╳             │   coordenador e troca de worker
              │          ╱  ╲           │
etapa 2   lote b, 200 passos     lote a, 200 passos     (em paralelo)
                         ╲      ╱
                    resumo no coordenador
```

Resultado esperado (conferido em Python):

```text
pendentes_etapa1 : [1] = [9]       # 200 passos não bastaram para 9 números
pendentes_etapa2 : [1] = [0]       # com 400, todos chegaram em 1
max_passos       : [1] = [307]
total_passos     : [1] = [4380]
verify: PASS
```

O `pendentes_etapa1 = 9` é a lição: o programa **sabe** que o combustível
não bastou, em vez de errar em silêncio. É o mesmo `resto` do fatorial com
acumulador do trabalho.

## O que descobrimos (o extremo)

Tudo medido no Maned 0.4.3 com o `bark-vm` (o mesmo núcleo dos workers).

| Limite | Valor | De quem é | Como aparece |
|---|---|---|---|
| Profundidade do `@unroll` | 1 a 256 | da linguagem | erro de compilação |
| Registradores por flow | 4096 (ABI v2); 256 num worker ABI v1 | do formato compilado: vale **até no local**, sem `@device` | recusa antes de enviar |
| Passos de Collatz por flow | **215** (216 dá 4106 valores) | consequência: ~19 valores por passo | idem |
| Memória por job | ~8,5 MB no `bark-vm` | só do worker: no local, o mesmo flow roda | recusa `ARENA`: 16384 números × 200 passos pediriam ~249 MB; cabem 6 passos |
| Faixa do `quantmin`/`quantmax` | tem que caber em 16 bits | do formato do fio | erro antes de enviar |
| Entrada escalar (`in::n = 6;`) | não cruza: precisa ser vetor ou matriz | do formato do fio | erro antes de enviar |
| Número literal num flow roteado (`x 2 mul`) | quebra **no worker** | do worker | `SHAPE_MISMATCH`, falando de `--in`, que não tem nada a ver |
| Worker que não responde | trocado pelo `bark-vm` em silêncio | do `maned-run` | só um `notice`; use `--no-vm-fallback` |
| Jobs ao mesmo tempo num worker | um por vez | do worker | jobs de outros grupos entram na fila |

Duas observações para levar ao professor:

- **O literal.** `x 2 mul` passa no `maned-lint` e no pré-voo e só falha no
  worker, com uma mensagem que aponta para o lugar errado. A saída foi
  fabricar as constantes a partir do próprio dado (`n n elemwise_sub` = 0,
  `not` de 0 = 1, `1 + 1` = 2). Isso combina com o tema: no cálculo lambda,
  nada vem de fora do termo.
- **A faixa de 16 bits** para cruzar o fio não aparece nas páginas do guia
  que lemos. O fallback está documentado (Remote workers, §14), mas é fácil
  de não ver.

## Problemas comuns

| Mensagem | Causa provável | O que fazer |
|---|---|---|
| `no devices found` | WSL em modo NAT, ou outra rede | use o IP direto, ou o modo espelhado (passo 3) |
| `GET /api/status ... failed: timeout` | IP errado, rede diferente, worker desligado | confira o IP na tela do worker; `rede.sh status` |
| autenticação recusada (`401`) | usuário ou senha | confira com o professor |
| `ran on Bark VM fallback` | worker não respondeu e o Maned usou o simulado | o `rede.sh` já bloqueia isso; rode `status` |
| `register file has 256 slots` | worker antigo (ABI v1) | o `rede.sh collatz` já se adapta sozinho |
| `quant directives do not fit` | `quantmax` acima de 32767 | use `mnd::quantmax=32767;` |

## Referências

- [Bark machines](https://maned-lang.com/bark-machines.html): o que é um worker e como ele aparece na rede
- [Remote workers](https://maned-lang.com/guides/remote-workers.html): `device::`, `@device`, jobs, o `bark-vm`
- [The kernel](https://maned-lang.com/kernel.html): por que bit a bit, e o plano de FPGA
- [Lambda calculus and the birds](https://maned-lang.com/guides/lambda-calculus.html): o IF sem desvio "routes", porque não há controle de fluxo para mandar
