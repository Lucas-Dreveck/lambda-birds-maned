"""6. Recursão sem nomes e 7. recursão limitada.

No cálculo λ não existem definições com nome; logo, uma função não pode
chamar a si mesma pelo nome. A saída é um combinador de ponto fixo: dado
um "passo" f, ele produz um termo R tal que R = f R. Smullyan chama de
sage bird (pássaro sábio) qualquer θ com θ f = f (θ f); o Y é o mais famoso.

    Y = λf.(λx.f (x x)) (λx.f (x x))

Sob avaliação estrita (Python), `x x` é calculado antes de f ser chamado,
e de novo, e de novo: loop infinito. O Z adia essa conta com uma
η-expansão, `λv. x x v`, que só roda quando a recursão é de fato usada.

    Z = λf.(λx.f (λv.x x v)) (λx.f (λv.x x v))

O item 7 imita o `@unroll(n)` do Maned: em vez de um ponto fixo, exatamente
n cópias do passo, e a chamada mais interna devolve o próprio argumento.
"""

from collections.abc import Callable

from lambda_birds import Term
from lambda_birds.birds import I
from lambda_birds.church_bool import IF, LAZY_IF
from lambda_birds.church_num import ADD, IS_ZERO, MUL, ONE, PRED, ZERO

# Y = λf.(λx.f (x x)) (λx.f (x x)) (sage bird; em Python nunca termina)
Y: Term = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))

# Z = λf.(λx.f (λv.x x v)) (λx.f (λv.x x v)) (Y estrito; sem nome de pássaro)
Z: Term = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))


# --- Passos: a função recursiva recebe "a si mesma" como `rec` --------------

def fact_step(rec: Callable[[int], int]) -> Callable[[int], int]:
    """Um passo do fatorial com int nativo."""
    return lambda n: 1 if n == 0 else n * rec(n - 1)


# FACT_STEP = λrec.λn. IF (IS_ZERO n) ONE (MUL n (rec (PRED n)))
FACT_STEP: Term = lambda rec: lambda n: (
    LAZY_IF(IS_ZERO(n))(lambda: ONE)(lambda: MUL(n)(rec(PRED(n))))
)

# FIB_STEP = λrec.λn. IF (IS_ZERO n) ZERO
#                        (IF (IS_ZERO (PRED n)) ONE
#                            (ADD (rec (PRED n)) (rec (PRED (PRED n)))))
FIB_STEP: Term = lambda rec: lambda n: (
    LAZY_IF(IS_ZERO(n))(lambda: ZERO)(lambda: (
        LAZY_IF(IS_ZERO(PRED(n)))(lambda: ONE)(lambda: (
            ADD(rec(PRED(n)))(rec(PRED(PRED(n))))
        ))
    ))
)

# O mesmo passo do fatorial com o IF estrito: os dois ramos são avaliados,
# então rec (PRED n) é chamado até para n = 0 e a recursão nunca para.
FACT_STEP_STRICT_IF: Term = lambda rec: lambda n: (
    IF(IS_ZERO(n))(ONE)(MUL(n)(rec(PRED(n))))
)

factorial: Callable[[int], int] = Z(fact_step)
FACT: Term = Z(FACT_STEP)
FIB: Term = Z(FIB_STEP)


# --- 7. Recursão limitada, como o @unroll(n) do Maned -----------------------

def unroll(n: int, step: Term) -> Term:
    """n cópias de `step`, encaixadas uma na outra; a mais interna recebe I
    e por isso devolve o argumento sem mudança. Sempre termina, mas, se n
    for pequeno demais, a resposta sai errada, sem erro nenhum.

    unroll(n, f) = f (f (... (f I))) = n f I, o numeral de Church n!"""
    if n < 0:
        raise ValueError("n precisa ser >= 0")
    rec = I
    for _ in range(n):
        rec = step(rec)
    return rec


def count_step(rec: Callable[[int], int]) -> Callable[[int], int]:
    """Passo que só conta quantas cópias atravessou: o "n fica visível na
    resposta", como no exemplo do guia do Maned."""
    return lambda depth: rec(depth + 1)
