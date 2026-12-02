"""3. Cálculo SKI: dois pássaros bastam.

S (Starling) e K (Kestrel) formam uma base completa: qualquer termo λ sem
variáveis livres pode ser escrito só com eles. Aqui derivamos alguns
pássaros a partir de S e K de duas formas:

1. Como funções Python, compondo os S e K de `birds.py`.
2. Como texto, com um redutor que mostra cada passo da reescrita.
   Ele só conhece as regras de S, K e I; qualquer outra letra é variável.

       I x     → x
       K x y   → x
       S x y z → x z (y z)
"""

from lambda_birds import Term
from lambda_birds.birds import K, S

# --- 1. Derivações como funções Python -------------------------------------

# I = S K K (Identity a partir de Starling e Kestrel)
I_SKI: Term = S(K)(K)

# KI = S K (Kite a partir de Starling e Kestrel)
KI_SKI: Term = S(K)

# B = S (K S) K (Bluebird a partir de Starling e Kestrel)
B_SKI: Term = S(K(S))(K)

# C = S (B B S) (K K) (Cardinal, usando o Bluebird derivado acima)
C_SKI: Term = S(B_SKI(B_SKI)(S))(K(K))

# M = S I I (Mockingbird a partir de Starling e Identity)
M_SKI: Term = S(I_SKI)(I_SKI)


# --- 2. Redutor passo a passo ----------------------------------------------

# Uma expressão é uma letra ("S", "x") ou uma aplicação (função, argumento).
type Expr = str | tuple[Expr, Expr]

ARITY: dict[str, int] = {"I": 1, "K": 2, "S": 3}


def parse(source: str) -> Expr:
    """Lê a notação do livro: cada letra é um termo, a aplicação associa à
    esquerda e espaços são opcionais. "S(KS)K" == "S (K S) K"."""
    tokens = [ch for ch in source if not ch.isspace()]
    for token in tokens:
        if not (token.isalpha() or token in "()"):
            raise ValueError(f"símbolo inválido: {token!r}")
    expr, pos = _parse_sequence(tokens, 0)
    if pos != len(tokens):
        raise ValueError("')' sem '(' correspondente")
    return expr


def _parse_sequence(tokens: list[str], pos: int) -> tuple[Expr, int]:
    expr: Expr | None = None
    while pos < len(tokens) and tokens[pos] != ")":
        if tokens[pos] == "(":
            item, pos = _parse_sequence(tokens, pos + 1)
            if pos >= len(tokens):
                raise ValueError("'(' sem ')' correspondente")
            pos += 1
        else:
            item, pos = tokens[pos], pos + 1
        expr = item if expr is None else (expr, item)
    if expr is None:
        raise ValueError("expressão vazia")
    return expr, pos


def show(expr: Expr) -> str:
    """Imprime com o mínimo de parênteses: S (K S) K f."""
    if isinstance(expr, str):
        return expr
    fn, arg = expr
    arg_text = f"({show(arg)})" if isinstance(arg, tuple) else arg
    return f"{show(fn)} {arg_text}"


def _unwind(expr: Expr) -> tuple[str, list[Expr]]:
    """Separa a cabeça dos argumentos: S a b c → ("S", [a, b, c])."""
    args: list[Expr] = []
    while isinstance(expr, tuple):
        expr, arg = expr
        args.append(arg)
    return expr, args[::-1]


def head(expr: Expr) -> str:
    """A letra mais à esquerda: head(f (g x) y) == "f"."""
    return _unwind(expr)[0]


def _rewind(head: Expr, args: list[Expr]) -> Expr:
    for arg in args:
        head = (head, arg)
    return head


def _contract(combinator: str, args: list[Expr]) -> Expr:
    match combinator, args:
        case "I", [x]:
            return x
        case "K", [x, _]:
            return x
        case "S", [x, y, z]:
            return ((x, z), (y, z))
    raise ValueError(f"sem regra para {combinator} com {len(args)} argumentos")


def step(expr: Expr) -> Expr | None:
    """Um passo de redução em ordem normal (o redex mais à esquerda e mais
    externo primeiro). Devolve None se a expressão já está em forma normal."""
    head, args = _unwind(expr)
    arity = ARITY.get(head)
    if arity is not None and len(args) >= arity:
        return _rewind(_contract(head, args[:arity]), args[arity:])
    # A cabeça não reduz: tenta os argumentos, da esquerda para a direita.
    for i, arg in enumerate(args):
        reduced = step(arg)
        if reduced is not None:
            return _rewind(head, [*args[:i], reduced, *args[i + 1:]])
    return None


def trace(expr: Expr, max_steps: int = 50) -> list[Expr]:
    """Todos os passos até a forma normal, ou os primeiros `max_steps`
    se a redução não terminar."""
    steps = [expr]
    for _ in range(max_steps):
        reduced = step(steps[-1])
        if reduced is None:
            break
        steps.append(reduced)
    return steps


def normal_form(expr: Expr, max_steps: int = 1000) -> Expr:
    """Reduz até a forma normal; falha se passar de `max_steps` passos."""
    result = trace(expr, max_steps)[-1]
    if step(result) is not None:
        raise RecursionError(f"sem forma normal em {max_steps} passos")
    return result
