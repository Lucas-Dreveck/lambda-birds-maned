"""4. Booleanos de Church: um booleano é uma escolha entre duas opções.

TRUE recebe duas coisas e fica com a primeira; FALSE fica com a segunda.
Ou seja, TRUE é o Kestrel e FALSE é o Kite. Com isso, "if" deixa de ser
uma construção da linguagem: `IF p a b` é só `p a b`.

Vários operadores lógicos acabam sendo pássaros já conhecidos:
    NOT p   = p FALSE TRUE   (o Cardinal C p também inverte a escolha)
    OR  p q = p p q          (é o Mockingbird: M p q = p p q)
    IF  p   = p              (é o Identity, após η-redução)
"""

from collections.abc import Callable

from lambda_birds import Term
from lambda_birds.birds import K, KI

# TRUE = λx.λy.x (Kestrel)
TRUE: Term = K

# FALSE = λx.λy.y (Kite)
FALSE: Term = KI

# NOT = λp.p FALSE TRUE
NOT: Term = lambda p: p(FALSE)(TRUE)

# AND = λp.λq.p q p (se p é falso, devolve o próprio p)
AND: Term = lambda p: lambda q: p(q)(p)

# OR = λp.λq.p p q (Mockingbird: se p é verdadeiro, devolve o próprio p)
OR: Term = lambda p: lambda q: p(p)(q)

# IF = λp.λa.λb.p a b (η-reduz para λp.p, o Identity)
IF: Term = lambda p: lambda a: lambda b: p(a)(b)


def LAZY_IF[R](p: Term) -> Callable[[Callable[[], R]], Callable[[Callable[[], R]], R]]:
    """IF para avaliação estrita: os ramos são thunks (funções sem
    argumentos) e só o ramo escolhido é chamado. É o que o item 6 usa."""
    return lambda then: lambda otherwise: p(then)(otherwise)()


def to_bool(p: Term) -> bool:
    """Booleano de Church → bool nativo: pergunta "True ou False?"."""
    return p(True)(False)


def from_bool(value: bool) -> Term:
    """bool nativo → booleano de Church."""
    return TRUE if value else FALSE
