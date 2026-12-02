from itertools import product

import pytest

from lambda_birds.birds import B, I, S, T
from lambda_birds.church_bool import FALSE, to_bool
from lambda_birds.church_num import (
    ADD, IS_ZERO, MUL, ONE, POW, PRED, SUCC, THREE, TWO, ZERO, from_int, to_int,
)
from lambda_birds.symbolic import variables

f, x = variables("f x")
SMALL = range(5)


# --- Um número é "aplicar f, n vezes" --------------------------------------

def test_numerais_aplicam_f_n_vezes() -> None:
    assert ZERO(f)(x) == x
    assert ONE(f)(x) == f(x)
    assert TWO(f)(x) == f(f(x))
    assert THREE(f)(x) == f(f(f(x)))


def test_succ_aplica_f_mais_uma_vez() -> None:
    for n in [ZERO, ONE, TWO, THREE]:
        assert SUCC(n)(f)(x) == f(n(f)(x))  # SUCC n f x = f (n f x)


def test_conversao_ida_e_volta() -> None:
    for k in range(10):
        assert to_int(from_int(k)) == k


def test_from_int_rejeita_negativos() -> None:
    with pytest.raises(ValueError):
        from_int(-1)


# --- Aritmética ------------------------------------------------------------

def test_add() -> None:
    for m, n in product(SMALL, SMALL):
        assert to_int(ADD(from_int(m))(from_int(n))) == m + n


def test_mul() -> None:
    for m, n in product(SMALL, SMALL):
        assert to_int(MUL(from_int(m))(from_int(n))) == m * n


def test_pow() -> None:
    for m, n in product(SMALL, SMALL):
        assert to_int(POW(from_int(m))(from_int(n))) == m**n


def test_add_e_somar_succ_m_vezes() -> None:
    for m, n in product(SMALL, SMALL):
        # m SUCC n: aplica SUCC, m vezes, a partir de n.
        assert to_int(from_int(m)(SUCC)(from_int(n))) == m + n


def test_is_zero() -> None:
    assert to_bool(IS_ZERO(ZERO)) is True
    for k in range(1, 5):
        assert to_bool(IS_ZERO(from_int(k))) is False


def test_pred() -> None:
    assert to_int(PRED(ZERO)) == 0  # não existe -1: PRED 0 = 0
    for k in range(1, 10):
        assert to_int(PRED(from_int(k))) == k - 1
    assert PRED(THREE)(f)(x) == f(f(x))


# --- As operações são pássaros conhecidos ----------------------------------

def test_zero_e_false_sao_o_mesmo_termo() -> None:
    assert ZERO is FALSE


def test_one_se_comporta_como_identity() -> None:
    assert ONE(f)(x) == I(f)(x)  # λf.λx.f x η-reduz para λf.f


def test_succ_e_s_b() -> None:
    for n in [ZERO, ONE, TWO, THREE]:
        assert S(B)(n)(f)(x) == SUCC(n)(f)(x)


def test_mul_e_o_bluebird() -> None:
    assert MUL is B
    assert MUL(TWO)(THREE)(f)(x) == from_int(6)(f)(x)


def test_pow_e_o_thrush() -> None:
    assert POW is T
    assert POW(TWO)(THREE)(f)(x) == from_int(8)(f)(x)
