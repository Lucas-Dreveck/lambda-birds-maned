import pytest

from lambda_birds.church_num import from_int, to_int
from lambda_birds.recursion import (
    FACT, FACT_STEP_STRICT_IF, FIB, Y, Z, count_step, fact_step, factorial, unroll,
)
from lambda_birds.ski import head, parse, show, trace
from lambda_birds.symbolic import variables

f, x = variables("f x")
FACTORIALS = [1, 1, 2, 6, 24, 120, 720]
FIBONACCI = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]


# --- Y: correto em ordem normal, loop em Python ----------------------------

def test_y_em_python_nao_termina() -> None:
    with pytest.raises(RecursionError):
        Y(fact_step)


def test_y_em_ordem_normal_produz_f_de_algo() -> None:
    # Y em SKI = S (K (S I I)) (S (S (K S) K) (K (S I I))).
    # Reduzindo "de fora para dentro", Y f vira f (...): a lei Y f = f (Y f).
    steps = trace(parse("S(K(SII))(S(S(KS)K)(K(SII)))f"), max_steps=20)
    unfolded = next(expr for expr in steps if head(expr) == "f")
    assert show(unfolded).startswith("f (")


# --- Z: a versão estrita ---------------------------------------------------

def test_z_satisfaz_a_lei_do_ponto_fixo() -> None:
    # Z g x = g (Z g) x: a resposta de Z g é a mesma que a de g aplicado a Z g.
    for n in range(7):
        assert Z(fact_step)(n) == fact_step(Z(fact_step))(n)


def test_fatorial_com_int_nativo() -> None:
    assert [factorial(n) for n in range(7)] == FACTORIALS


def test_fatorial_com_numerais_de_church() -> None:
    assert [to_int(FACT(from_int(n))) for n in range(7)] == FACTORIALS


def test_fibonacci_com_numerais_de_church() -> None:
    assert [to_int(FIB(from_int(n))) for n in range(11)] == FIBONACCI


def test_z_com_if_estrito_nao_termina() -> None:
    with pytest.raises(RecursionError):
        Z(FACT_STEP_STRICT_IF)(from_int(3))


# --- 7. unroll(n), como o @unroll(n) do Maned ------------------------------

def test_unroll_deixa_n_visivel_na_resposta() -> None:
    assert unroll(5, count_step)(0) == 5
    assert unroll(3, count_step)(0) == 3


def test_unroll_suficiente_coincide_com_z() -> None:
    for n in range(7):
        assert unroll(10, fact_step)(n) == factorial(n)


def test_unroll_insuficiente_da_resposta_errada_sem_erro() -> None:
    # 6 * 5 * 4 * I(3) = 360: a cópia mais interna devolve o argumento.
    assert unroll(3, fact_step)(6) == 360
    assert factorial(6) == 720


def test_unroll_e_o_numeral_de_church() -> None:
    # unroll(n, f) = f (f (... (f I))) = n f I
    for n in range(5):
        assert unroll(n, count_step)(0) == from_int(n)(count_step)(lambda d: d)(0)
    assert unroll(2, f) == from_int(2)(f)(unroll(0, f)) == f(f(unroll(0, f)))


def test_unroll_rejeita_n_negativo() -> None:
    with pytest.raises(ValueError):
        unroll(-1, fact_step)
