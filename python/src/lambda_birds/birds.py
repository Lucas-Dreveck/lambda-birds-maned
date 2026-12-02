"""2. Os pássaros: combinadores com os nomes de "To Mock a Mockingbird".

Um combinador é uma abstração λ sem variáveis livres: ele só rearranja,
copia ou descarta os próprios argumentos. Smullyan imagina cada um como um
pássaro: você "chama" um nome (aplica um argumento) e ele "responde" com
outro.

Notas sobre os nomes:
- Kite (KI) NÃO aparece no livro de Smullyan. O nome foi popularizado
  depois, em material da comunidade de programação funcional.
- Mockingbird (M) e Warbler (W) são pássaros diferentes; vale M = W I.
"""

from dataclasses import dataclass

from lambda_birds import Term

# I = λx.x (Identity bird; Smullyan também o chama de "idiot bird")
I: Term = lambda x: x

# K = λx.λy.x (Kestrel)
K: Term = lambda x: lambda y: x

# KI = λx.λy.y (Kite: o Kestrel aplicado ao Identity)
KI: Term = K(I)

# M = λx.xx (Mockingbird)
M: Term = lambda x: x(x)

# W = λx.λy.xyy (Warbler)
W: Term = lambda x: lambda y: x(y)(y)

# C = λf.λx.λy.fyx (Cardinal)
C: Term = lambda f: lambda x: lambda y: f(y)(x)

# B = λf.λg.λx.f(gx) (Bluebird)
B: Term = lambda f: lambda g: lambda x: f(g(x))

# T = λx.λf.fx (Thrush)
T: Term = lambda x: lambda f: f(x)

# S = λx.λy.λz.xz(yz) (Starling)
S: Term = lambda x: lambda y: lambda z: x(z)(y(z))


@dataclass(frozen=True)
class BirdInfo:
    """Ficha de um pássaro, usada pela demo e pelo README."""

    letter: str
    name: str
    term: str
    law: str
    analogy: str
    combinator: Term


CATALOG: tuple[BirdInfo, ...] = (
    BirdInfo("I", "Identity", "λx.x", "I x = x",
             "O papagaio: repete exatamente o que ouve.", I),
    BirdInfo("K", "Kestrel", "λx.λy.x", "K x y = x",
             "Guarda a primeira coisa que ouve e ignora a segunda.", K),
    BirdInfo("KI", "Kite*", "λx.λy.y", "KI x y = y",
             "Ignora a primeira coisa e fica com a segunda.", KI),
    BirdInfo("M", "Mockingbird", "λx.xx", "M x = x x",
             "Imitador: faz o pássaro x ouvir o próprio nome.", M),
    BirdInfo("W", "Warbler", "λx.λy.xyy", "W x y = x y y",
             "Duplica: entrega o y para o x duas vezes.", W),
    BirdInfo("C", "Cardinal", "λf.λx.λy.fyx", "C f x y = f y x",
             "Troca a ordem dos dois argumentos de f.", C),
    BirdInfo("B", "Bluebird", "λf.λg.λx.f(gx)", "B f g x = f (g x)",
             "Compõe: passa x por g e o resultado por f.", B),
    BirdInfo("T", "Thrush", "λx.λf.fx", "T x f = f x",
             "Inverte quem aplica quem: x se entrega a f.", T),
    BirdInfo("S", "Starling", "λx.λy.λz.xz(yz)", "S x y z = x z (y z)",
             "Distribui z para x e para y e aplica um resultado ao outro.", S),
)
