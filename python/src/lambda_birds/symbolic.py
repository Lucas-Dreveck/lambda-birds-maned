"""Variáveis simbólicas para enxergar (e testar) reduções.

Funções não podem ser comparadas por igualdade: `lambda x: x == lambda x: x`
é False. Para provar uma lei como `S f g x = f x (g x)`, aplicamos os
pássaros a *variáveis livres*. Uma variável livre não reduz: aplicá-la só
monta a árvore da aplicação. Assim o resultado vira um dado comparável e
imprimível:

    >>> f, g, x = variables("f g x")
    >>> print(f(x)(g(x)))
    f x (g x)
"""

from dataclasses import dataclass


@dataclass(frozen=True, repr=False)
class Sym:
    """Variável livre: aplicada a algo, vira uma aplicação `App`."""

    name: str

    def __call__(self, arg: object) -> "App":
        return App(self, arg)

    def __repr__(self) -> str:
        return self.name


@dataclass(frozen=True, repr=False)
class App:
    """Aplicação que não reduz mais: `fn arg`."""

    fn: "Sym | App"
    arg: object

    def __call__(self, arg: object) -> "App":
        return App(self, arg)

    def __repr__(self) -> str:
        # A aplicação associa à esquerda: f x y = (f x) y.
        # Só o argumento composto precisa de parênteses: f x (g x).
        arg = f"({self.arg!r})" if isinstance(self.arg, App) else repr(self.arg)
        return f"{self.fn!r} {arg}"


def variables(names: str) -> tuple[Sym, ...]:
    """Cria várias variáveis livres de uma vez: variables("f g x")."""
    return tuple(Sym(name) for name in names.split())
