# Lógica do cálculo lambda (combinadores) em Maned

Grupo 5, Tema 5. Uma demonstração executável, **escrita em Maned**, da tese do
guia [Lambda calculus and the birds](https://maned-lang.com/guides/lambda-calculus.html):
*numa linguagem postfix você não chama os combinadores, porque as operações de
pilha **são** os combinadores*. A partir disso construímos lógica (booleanos de
Church), números (numerais de Church) e recursão (`@unroll(n)` no lugar do Y),
e mostramos o que a linguagem recusa e por quê.

## Como executar

O Maned roda em Linux e macOS. **No Windows ele não roda nativamente**: é uma
decisão do autor, não um descuido. Use o WSL (Ubuntu 22.04+).

```bash
# uma vez: instala o Maned em ../.tools/maned (sem sudo, sem mexer no PATH)
wsl bash scripts/instalar.sh

wsl bash testes.sh            # 59 verificações (leis, saídas, casos, recusas)
wsl bash demo.sh              # demo completa, em sequência
wsl bash demo.sh --pausa      # espera Enter entre as seções (apresentação)
wsl bash demo.sh --secao 6    # só uma seção (1 a 6)
```

No Linux ou no macOS, rode o mesmo comando sem o `wsl`. Se `maned-run` já estiver
no PATH, ele é usado. Também dá para apontar a pasta dos binários com `MANED_BIN=...`.

Cada arquivo também roda sozinho, por exemplo
`maned-run src/04_recursao.mnd --flow fatorial --in n=7`.

## Estrutura

```
lambda-birds-maned/
├── src/
│   ├── 01_passaros.mnd     # I K KI W C B T S como operações de pilha + leis
│   ├── 02_booleanos.mnd    # TRUE=K=1, FALSE=KI=0, IF/NOT/AND/OR como termos λ
│   ├── 03_numerais.mnd     # numeral n = repeat(n); SUCC ADD MUL POW
│   └── 04_recursao.mnd     # @unroll(n) + máscara: fatorial, Fibonacci, combustível
├── recusas/                # 7 programas que o Maned TEM que rejeitar
├── esperado/               # saídas esperadas (golden files) de src/
├── testes.sh               # a suíte de testes
├── demo.sh                 # a demo ao vivo
├── scripts/                # instalar.sh e comum.sh
├── python/                 # contraponto: a versão original do grupo em Python
└── rede/                   # extra: o mesmo tema nos workers Bark (ver abaixo)
```

## Os pássaros

| Pássaro | Letra | Termo λ | Maned (postfix) | Exemplo que roda | Python (contraponto) |
|---|---|---|---|---|---|
| Identity | I | λx.x | `x` | `x mesmo =` | `lambda x: x` |
| Kestrel | K | λx.λy.x | `x y drop` | `x y drop k_fica_x =` | `lambda x: lambda y: x` |
| Kite¹ | KI | λx.λy.y | `x y swap drop` | `x y swap drop ki_fica_y =` | `K(I)` |
| Warbler | W | λf.λx.f x x | `x dup f` | `x dup matmul w_quadrado =` | `lambda f: lambda x: f(x)(x)` |
| Cardinal | C | λf.λx.λy.f y x | `x y swap f` | `x y swap elemwise_sub c_depois =` | `lambda f: lambda x: lambda y: f(y)(x)` |
| Bluebird | B | λf.λg.λx.f (g x) | `x g f` | `x transpose relu b =` | `lambda f: lambda g: lambda x: f(g(x))` |
| Thrush | T | λx.λf.f x | `x f` | `x transpose t_aplica =` | `lambda x: lambda f: f(x)` |
| Starling | S | λf.λg.λx.f x (g x) | `x dup g f` ² | `z dup relu elemwise_add s =` | `lambda x: lambda y: lambda z: x(z)(y(z))` |
| Mockingbird | M | λx.x x | **não existe** ³ | (recusado: `recusas/07`) | `lambda x: x(x)` |
| Sage bird | Y | λf.(λx.f(x x))(λx.f(x x)) | **recusado** ⁴ | `@unroll(n)` no lugar | `RecursionError` |

¹ O nome *Kite* não está no livro de Smullyan. Ele veio depois, da comunidade de
programação funcional, e é o nome usado pelo guia do Maned.
² O guia não traz grafia postfix para S. Essa derivação é nossa, e a lei é
verificada em `src/01_passaros.mnd` (`lei_s`, `lei_skk`).
³ Valores em Maned são tensores de inteiros, nunca funções. Por isso não existe
auto-aplicação, e o `mockingbird` é um nome reservado e recusado.
⁴ O `ycombinator` é reservado e recusado: sob avaliação estrita, um ponto fixo diverge.

Repare que em W, C, B, T e S o `f`/`g` é sempre uma operação **fixa** no código.
O Maned é de primeira ordem: o combinador vira o *formato* da expressão, não uma
função que se aplica. Por isso B, T e I não custam nada em tempo de execução: são
a própria notação.

## O que cada módulo mostra

**Pássaros.** É a tabela do guia rodando, com as leis verificadas *por computação*:
`==` devolve uma máscara 0/1, e uma saída `lei_*` toda em 1 mostra que a lei vale para aquelas entradas
(o padrão "assert by computing" do próprio guia de álgebra linear). Inclui
`I = S K g`: `x dup relu drop` devolve `x`.

**Booleanos.** O booleano de Church vira uma máscara, e o IF vira
`escolhe(c,a,b) = c*a + (1-c)*b`. Com isso, NOT, AND e OR são *literalmente* os
termos λ clássicos em postfix (`p 0 1 escolhe`, `p q p escolhe`, `p dup q escolhe`),
e as leis conferem com os operadores nativos `not`/`and`/`or`. Um `swap` (o
Cardinal) troca K por KI e transforma max em min.

**Numerais.** O guia não fala de numerais, então a ponte é nossa: "aplicar f n
vezes" é `repeat(n)`/`@unroll(n)`. SUCC e ADD são composição (escrever um depois
do outro: o Bluebird), MUL é repetir um bloco e POW é repetir o Warbler (`x dup add`).
O limite fica explícito: f fixo e n literal. O numeral vira macro, não valor, e
por isso não existe PRED nem `repeat(0)`.

**Recursão.** Com `@unroll(n)` mais a máscara de Church como caso base, temos um
"ponto fixo com combustível", a alternativa que o próprio guia cita para o Y.
O fatorial com acumulador expõe o `resto` (se for > 0, faltou combustível).
Falhas silenciosas, todas testadas:
- `@unroll(3)` para 6! dá 120 no estilo acumulador e 360 no estilo direto.
- O estilo direto precisa de **n+1** cópias. Com n=12 e `@unroll(12)` ele dá 0.
- `fib(31)` com `@unroll(30)` devolve `fib(30)`.
- 13! dá a volta em int32 sem aviso (mod 2^32 é contrato documentado da
  linguagem). Só `--trap-overflow` pega, porque o `quantmax` do preâmbulo
  limita entradas, não contas.

**Recusas.** Sete programas que o Maned *tem* que rejeitar: chamar `kestrel`
pelo nome, `ycombinator`, lambda anônima (`x => x`, retirada, E017), recursão
mútua, auto-chamada sem `@unroll`, `repeat(0)` e `mockingbird`. O teste
falha se algum deles passar a rodar.

## Por que o Maned evita o Y (item 7 do escopo)

Sob avaliação estrita, `Y f = f (Y f)` tenta calcular o argumento antes da
chamada e nunca termina. O Maned não oferece um ponto fixo ilimitado. No lugar
dele há `@unroll(n)`: na compilação, o corpo é expandido em exatamente n cópias,
e a chamada mais interna devolve os próprios argumentos (`returns[i] = args[i]`).
Não há desvio em tempo de execução, então o caso base precisa ser aritmético
(a máscara de Church). A lição sobre linguagens totais é uma troca:

- **O que se ganha:** todo programa termina, e o custo é conhecido na compilação.
  Isso é o que permite rodar igual na CPU, em FPGA ou num worker remoto.
- **O que se perde:** a linguagem deixa de ser Turing-completa, e o programador
  passa a escolher um limite suficiente. Se errar, a resposta sai errada **em
  silêncio**.

O estilo com acumulador pelo menos deixa o erro detectável.

## Extra: na rede (workers Bark)

A pasta [rede/](rede/README.md) leva a ideia do ponto fixo com combustível para
os workers Bark, as máquinas que só executam Maned. Uma recursão de Collatz
(um laço que ninguém sabe provar que termina) é cortada em jobs de tamanho
fixo e dividida entre dois workers, com `--verify` bit a bit. No caminho,
medimos as paredes: 215 passos por flow (4096 registradores), ~8,5 MB por
job, a faixa de 16 bits do fio e o número literal que só quebra no worker.
Sem workers por perto, tudo roda no `bark-vm` local:

```bash
wsl bash rede/rede.sh tudo
```

Para testar nos workers do professor, siga o roteiro curto
[rede/TESTAR.md](rede/TESTAR.md).

## Verificado

Tudo aqui foi rodado no Maned 0.4.3 (WSL, Ubuntu 22.04): os exemplos do guia
(`[5, 1]` com `@unroll(5)`, `[3, 1]` com `@unroll(3)`, a tabela de stack ops
80/−80/−80/−97/80) e cada saída em `esperado/`. A suíte também foi testada por
mutação: quebrar uma lei, uma saída ou uma recusa faz o `testes.sh` falhar.

## Referências

- Maned, "Lambda calculus and the birds": https://maned-lang.com/guides/lambda-calculus.html
- Maned, exemplo `example_lambda_birds.mnd` e especificação RPN, §11 (Calls & Helpers)
- Raymond Smullyan, *To Mock a Mockingbird* (1985)
