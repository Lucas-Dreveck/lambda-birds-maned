"""1. Fundamentos: abstração, aplicação e currying em Python.

    Cálculo λ          Python
    ---------          ------
    λx. x + 1          lambda x: x + 1        (abstração)
    f a                f(a)                   (aplicação)
    f a b              f(a)(b)                (aplicação associa à esquerda)
    λa.λb. a + b       lambda a: lambda b: a + b   (currying)

O `lambda` do Python aceita uma única expressão, sem comandos. É a mesma
restrição do corpo de uma abstração λ, o que o torna um bom espelho do
cálculo. Ao longo do projeto atribuímos lambdas a nomes de propósito (o
PEP 8 desencoraja isso), para que o código fique igual ao termo λ.
"""

from collections.abc import Callable

# Abstração: λx. x + 1
succ: Callable[[int], int] = lambda x: x + 1


def apply[A, B](f: Callable[[A], B], x: A) -> B:
    """Aplicação explícita: f x."""
    return f(x)


def add_pair(a: int, b: int) -> int:
    """Soma "à moda Python": uma função de dois argumentos ao mesmo tempo."""
    return a + b


# Currying: λa.λb. a + b, uma função que devolve outra função.
add: Callable[[int], Callable[[int], int]] = lambda a: lambda b: a + b

# Aplicação parcial: fixar o primeiro argumento cria uma nova função.
# O lambda interno é um closure: ele "lembra" que a = 10.
add10: Callable[[int], int] = add(10)


def curry[A, B, R](f: Callable[[A, B], R]) -> Callable[[A], Callable[[B], R]]:
    """Transforma f(a, b) em f(a)(b)."""
    return lambda a: lambda b: f(a, b)


def uncurry[A, B, R](f: Callable[[A], Callable[[B], R]]) -> Callable[[A, B], R]:
    """Transforma f(a)(b) em f(a, b)."""
    return lambda a, b: f(a)(b)
