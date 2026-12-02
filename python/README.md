# Contraponto em Python: o cálculo lambda que o Maned recusa

> **Papel desta pasta.** O trabalho principal está em Maned (`../src`). Esta é a
> versão original do grupo, mantida como **contraponto**: em Python as funções
> são valores, então dá para escrever M, Y, Z, numerais de Church de verdade e
> um redutor SKI. É exatamente o que o Maned não deixa escrever, e o contraste
> explica o porquê. Na apresentação, só a seção 6 desta demo é usada.

Grupo 5, Tema 5. Uma demonstração executável de que **funções de um único argumento
bastam** para construir lógica, números e recursão, usando os nomes de pássaros de
*To Mock a Mockingbird* (Raymond Smullyan).

## Como executar

Requer **Python 3.12+** (usamos o alias recursivo `type Term = Callable[[Term], Term]`).
A única dependência é o pytest.

```bash
cd python
python -m pip install pytest

python -m pytest -v          # 72 testes, todas as leis de redução
python demo.py               # demo completa, em sequência
python demo.py --pausa       # espera Enter entre as seções (apresentação)
python demo.py --secao 6     # só uma seção (1 a 7)
```

## Estrutura

```
lambda-birds/
├── demo.py                  # a demo ao vivo
├── src/lambda_birds/
│   ├── __init__.py          # o tipo Term
│   ├── symbolic.py          # variáveis livres para enxergar e testar reduções
│   ├── fundamentos.py       # 1. abstração, aplicação, currying
│   ├── birds.py             # 2. I, K, KI, M, W, C, B, T, S
│   ├── ski.py               # 3. derivações a partir de S e K + redutor passo a passo
│   ├── church_bool.py       # 4. TRUE, FALSE, NOT, AND, OR, IF, LAZY_IF
│   ├── church_num.py        # 5. ZERO, SUCC, ADD, MUL, POW, IS_ZERO, PRED
│   └── recursion.py         # 6. Y, Z, fatorial, Fibonacci; 7. unroll(n)
└── tests/                   # um arquivo de teste por módulo
```

## Os pássaros

| Pássaro | Letra | Termo λ | Código |
|---|---|---|---|
| Identity | I | λx.x | `lambda x: x` |
| Kestrel | K | λx.λy.x | `lambda x: lambda y: x` |
| Kite¹ | KI | λx.λy.y | `K(I)` |
| Mockingbird | M | λx.xx | `lambda x: x(x)` |
| Warbler | W | λx.λy.xyy | `lambda x: lambda y: x(y)(y)` |
| Cardinal | C | λf.λx.λy.fyx | `lambda f: lambda x: lambda y: f(y)(x)` |
| Bluebird | B | λf.λg.λx.f(gx) | `lambda f: lambda g: lambda x: f(g(x))` |
| Thrush | T | λx.λf.fx | `lambda x: lambda f: f(x)` |
| Starling | S | λx.λy.λz.xz(yz) | `lambda x: lambda y: lambda z: x(z)(y(z))` |
| Sage bird² | Y | λf.(λx.f(xx))(λx.f(xx)) | `lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))` |
| (sem nome)³ | Z | λf.(λx.f(λv.xxv))(λx.f(λv.xxv)) | `lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))` |

¹ O nome Kite **não** aparece no livro de Smullyan; foi popularizado depois por
material da comunidade de programação funcional.
² No livro, *sage bird* é qualquer θ com θx = x(θx); o Y de Curry é um deles.
³ O Z é a versão do Y para avaliação estrita e não tem nome de pássaro no livro.

## O que cada módulo mostra

**SKI (`ski.py`).** S e K bastam: `I = S K K`, `KI = S K`, `B = S (K S) K`,
`C = S (B B S) (K K)` e `M = S I I`. O redutor imprime cada passo da reescrita;
o Cardinal escrito só com S e K chega a `f y x` em 10 passos.

**Booleanos (`church_bool.py`).** Um booleano é uma escolha: `TRUE = K` e
`FALSE = KI`. Vários operadores são pássaros: `OR = M`, `NOT p ≈ C p`,
`IF ≈ I`. Sob avaliação estrita, `IF` avalia os dois ramos; `LAZY_IF` recebe
os ramos como *thunks* e só chama o escolhido.

**Numerais (`church_num.py`).** O número n é "aplicar f, n vezes".
`ZERO = KI` (o mesmo termo que FALSE), `SUCC = S B`, `MUL = B`, `POW = T`.
`IS_ZERO` e `PRED` existem para o fatorial e o Fibonacci do item 6.

**Recursão (`recursion.py`).** Em Python, `Y(f)` estoura a pilha: a linguagem
avalia `x x` antes de chamar f, sem fim. No redutor SKI, que usa ordem normal,
o mesmo Y se desdobra em `f (...)`: o problema é a ordem de avaliação, não o Y.
O Z adia `x x` com a η-expansão `λv. x x v`; com ele calculamos fatorial e
Fibonacci usando só numerais de Church.

## Comparação com o Maned

O guia "Lambda calculus and the birds" da linguagem Maned explica que o nome
`ycombinator` é reservado e recusado: sob avaliação estrita, um combinador de
ponto fixo diverge, e uma linguagem total não pode oferecer um ponto fixo
ilimitado. No lugar do Y, o Maned oferece `@unroll(n)`: uma expansão de macro
com exatamente n cópias, em que a chamada mais interna devolve os próprios
argumentos. Recursão mútua é sempre erro. A lição sobre linguagens totais é uma
troca: ao abrir mão do Y, a linguagem garante que todo programa termina, mas
deixa de ser Turing-completa e passa ao programador o dever de escolher um
limite suficiente. A função `unroll(n, step)` deste projeto reproduz esse
comportamento e mostra os dois lados: sempre termina, mas com n pequeno a
resposta sai errada em silêncio (`unroll(3, fact_step)(6) == 360`).
Conferido no Maned 0.4.3: o fatorial escrito no estilo direto com `@unroll(3)`
também dá 360; escrito com acumulador dá 120 (`../src/04_recursao.mnd`). E
`unroll(n, f) = n f I` mostra que recursão limitada é, no fundo, iteração com
um numeral de Church.

## Decisões de implementação

- **Variáveis simbólicas.** Funções não podem ser comparadas com `==`. Por isso
  os testes aplicam os pássaros a variáveis livres (`symbolic.py`), que não
  reduzem e só registram a aplicação: `S(f)(g)(x) == f(x)(g(x))` lê como a lei
  `S f g x = f x (g x)`. As demais leis são testadas convertendo para `bool`/`int`.
- **Tipos.** `type Term = Callable[[Term], Term]` é o "tipo universal" do cálculo
  não tipado. Numerais usados com f: A → A têm o tipo genérico `Church[A]`, mas
  PRED e POW usam um numeral em tipos diferentes na mesma expressão, então as
  operações ficam com `Term`. O Python não verifica tipos em tempo de execução;
  as anotações documentam e servem a mypy/pyright.
- **Lambdas com nome.** O PEP 8 desencoraja `K = lambda x: ...`; aqui é proposital,
  para o código ficar igual ao termo λ.

## Referências

- Raymond Smullyan, *To Mock a Mockingbird* (1985).
- Maned, "Lambda calculus and the birds":
  https://maned-lang.com/guides/lambda-calculus.html
