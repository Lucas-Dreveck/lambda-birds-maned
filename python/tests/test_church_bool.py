from itertools import product

from lambda_birds.birds import C, I, M
from lambda_birds.church_bool import (
    AND, FALSE, IF, LAZY_IF, NOT, OR, TRUE, from_bool, to_bool,
)
from lambda_birds.symbolic import variables

a, b = variables("a b")
BOOLS = [TRUE, FALSE]
PAIRS = list(product(BOOLS, BOOLS))


# --- TRUE e FALSE são escolhas --------------------------------------------

def test_true_escolhe_o_primeiro() -> None:
    assert TRUE(a)(b) == a


def test_false_escolhe_o_segundo() -> None:
    assert FALSE(a)(b) == b


def test_conversao_ida_e_volta() -> None:
    assert to_bool(TRUE) is True
    assert to_bool(FALSE) is False
    assert from_bool(True) is TRUE
    assert from_bool(False) is FALSE


# --- Tabelas-verdade -------------------------------------------------------

def test_not() -> None:
    assert NOT(TRUE) is FALSE
    assert NOT(FALSE) is TRUE


def test_and() -> None:
    for p, q in PAIRS:
        assert to_bool(AND(p)(q)) == (to_bool(p) and to_bool(q))


def test_or() -> None:
    for p, q in PAIRS:
        assert to_bool(OR(p)(q)) == (to_bool(p) or to_bool(q))


def test_if() -> None:
    assert IF(TRUE)(a)(b) == a
    assert IF(FALSE)(a)(b) == b


def test_de_morgan() -> None:
    for p, q in PAIRS:
        assert to_bool(NOT(AND(p)(q))) == to_bool(OR(NOT(p))(NOT(q)))


# --- Os operadores são pássaros conhecidos ---------------------------------

def test_not_com_cardinal() -> None:
    # C p x y = p y x: troca as opções, então inverte o booleano.
    for p in BOOLS:
        assert to_bool(C(p)) == to_bool(NOT(p))


def test_or_e_o_mockingbird() -> None:
    for p, q in PAIRS:
        assert M(p)(q) is OR(p)(q)  # M p q = p p q


def test_if_e_o_identity() -> None:
    for p in BOOLS:
        assert I(p)(a)(b) == IF(p)(a)(b)


# --- Avaliação estrita: o Python avalia os dois ramos ----------------------

def test_if_estrito_avalia_os_dois_ramos() -> None:
    called: list[str] = []

    def branch(name: str) -> str:
        called.append(name)
        return name

    assert IF(TRUE)(branch("então"))(branch("senão")) == "então"
    assert called == ["então", "senão"]  # o "senão" rodou à toa


def test_lazy_if_avalia_so_o_ramo_escolhido() -> None:
    called: list[str] = []

    def branch(name: str) -> str:
        called.append(name)
        return name

    assert LAZY_IF(FALSE)(lambda: branch("então"))(lambda: branch("senão")) == "senão"
    assert called == ["senão"]
