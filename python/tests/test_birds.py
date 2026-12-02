"""Leis de redução dos pássaros, provadas com variáveis simbólicas.

Cada assert lê como a lei do livro: `K(a)(b) == a` é `K a b = a`.
"""

import pytest

from lambda_birds.birds import B, C, CATALOG, I, K, KI, M, S, T, W
from lambda_birds.symbolic import variables

a, b, f, g, x, y = variables("a b f g x y")


# --- Leis de redução -------------------------------------------------------

def test_identity() -> None:
    assert I(a) == a  # I x = x


def test_kestrel() -> None:
    assert K(a)(b) == a  # K x y = x


def test_kite() -> None:
    assert KI(a)(b) == b  # KI x y = y


def test_mockingbird() -> None:
    assert M(x) == x(x)  # M x = x x


def test_warbler() -> None:
    assert W(f)(x) == f(x)(x)  # W x y = x y y


def test_cardinal() -> None:
    assert C(f)(x)(y) == f(y)(x)  # C f x y = f y x


def test_bluebird() -> None:
    assert B(f)(g)(x) == f(g(x))  # B f g x = f (g x)


def test_thrush() -> None:
    assert T(x)(f) == f(x)  # T x f = f x


def test_starling() -> None:
    assert S(f)(g)(x) == f(x)(g(x))  # S x y z = x z (y z)


# --- Relações entre pássaros (todas do livro, exceto o nome Kite) ----------

def test_mockingbird_e_warbler_com_identity() -> None:
    assert W(I)(x) == M(x)  # M = W I


def test_kite_e_cardinal_com_kestrel() -> None:
    assert C(K)(a)(b) == KI(a)(b)  # KI = C K


def test_thrush_e_cardinal_com_identity() -> None:
    assert C(I)(x)(f) == T(x)(f)  # T = C I


def test_mockingbird_de_identity_e_identity() -> None:
    assert M(I) is I  # M I = I I = I


def test_mockingbird_de_si_mesmo_nao_termina() -> None:
    # M M = M M = M M = ... (o termo Ω). Em Python, a pilha estoura.
    with pytest.raises(RecursionError):
        M(M)


# --- Os pássaros também funcionam com funções Python comuns ---------------

def test_passaros_com_funcoes_nativas() -> None:
    assert B(len)(str.strip)("  abc  ") == 3  # len(strip(s))
    assert C(lambda p: lambda q: p - q)(1)(10) == 9  # 10 - 1
    assert T(4)(lambda n: n * n) == 16
    assert S(lambda n: lambda d: n + d)(lambda n: n * 2)(5) == 15  # 5 + 10


def test_catalogo_confere_com_as_leis() -> None:
    assert [bird.letter for bird in CATALOG] == ["I", "K", "KI", "M", "W", "C", "B", "T", "S"]
    for bird in CATALOG:
        assert bird.term.startswith("λ")
        assert callable(bird.combinator)
