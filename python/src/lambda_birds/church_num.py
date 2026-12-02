"""5. Numerais de Church: um número n é "aplicar f, n vezes".

    ZERO  = λf.λx.x
    ONE   = λf.λx.f x
    TWO   = λf.λx.f (f x)
    THREE = λf.λx.f (f (f x))

Algumas operações aritméticas também são pássaros conhecidos:
    ZERO = KI (é o mesmo termo que FALSE)
    SUCC = S B
    MUL  = B (multiplicar é compor)
    POW  = T (m^n = n m)

Tipos: um numeral usado com f: A → A tem o tipo genérico `Church[A]`.
Já PRED e POW precisam usar o numeral em tipos diferentes dentro da mesma
expressão, algo que esse tipo simples não expressa. Por isso as
operações usam o tipo universal `Term`.
"""

from collections.abc import Callable

from lambda_birds import Term
from lambda_birds.birds import B, I, K, KI, T
from lambda_birds.church_bool import FALSE, TRUE

type Church[A] = Callable[[Callable[[A], A]], Callable[[A], A]]

# ZERO = λf.λx.x (Kite: aplica f zero vezes)
ZERO: Term = KI

# SUCC = λn.λf.λx.f (n f x) (equivale a S B: Starling e Bluebird)
SUCC: Term = lambda n: lambda f: lambda x: f(n(f)(x))

# ADD = λm.λn.λf.λx.m f (n f x) (aplica f n vezes e depois mais m vezes)
ADD: Term = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))

# MUL = λm.λn.λf.m (n f) (Bluebird: repetir m vezes o bloco "f, n vezes")
MUL: Term = B

# POW = λm.λn.n m (Thrush: aplicar "multiplicar por m", n vezes)
POW: Term = T

# IS_ZERO = λn.n (K FALSE) TRUE (qualquer aplicação de f vira FALSE)
IS_ZERO: Term = lambda n: n(K(FALSE))(TRUE)

# PRED = λn.λf.λx.n (λg.λh.h (g f)) (K x) I
# (truque de Kleene: percorre n passos "atrasado" em um, descartando
# a primeira aplicação de f com K x)
PRED: Term = lambda n: lambda f: lambda x: n(lambda g: lambda h: h(g(f)))(K(x))(I)

ONE: Term = SUCC(ZERO)
TWO: Term = SUCC(ONE)
THREE: Term = SUCC(TWO)


def to_int(n: Church[int]) -> int:
    """Numeral de Church → int nativo: conta quantas vezes f é aplicada."""
    return n(lambda k: k + 1)(0)


def from_int(value: int) -> Term:
    """int nativo (>= 0) → numeral de Church."""
    if value < 0:
        raise ValueError("numerais de Church representam só naturais")
    numeral = ZERO
    for _ in range(value):
        numeral = SUCC(numeral)
    return numeral
