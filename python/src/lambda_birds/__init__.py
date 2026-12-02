"""Lógica do cálculo lambda com combinadores ("pássaros") em Python.

No cálculo lambda não tipado, todo termo é uma função que recebe um termo
e devolve um termo. O alias recursivo abaixo (Python 3.12+) diz exatamente
isso. O Python não verifica tipos em tempo de execução; o alias serve para
documentar e para verificadores estáticos como mypy/pyright.
"""

from collections.abc import Callable

type Term = Callable[[Term], Term]
