"""Derivações a partir de S e K, provadas de duas formas: como funções
Python (com variáveis simbólicas) e como reescrita de texto passo a passo."""

import pytest

from lambda_birds.ski import (
    B_SKI, C_SKI, I_SKI, KI_SKI, M_SKI, normal_form, parse, show, step, trace,
)
from lambda_birds.symbolic import variables

a, b, f, g, x, y = variables("a b f g x y")


# --- Derivações como funções Python ----------------------------------------

def test_identity_e_skk() -> None:
    assert I_SKI(x) == x  # S K K x = x


def test_kite_e_sk() -> None:
    assert KI_SKI(a)(b) == b  # S K a b = b


def test_bluebird_e_s_ks_k() -> None:
    assert B_SKI(f)(g)(x) == f(g(x))  # S (K S) K f g x = f (g x)


def test_cardinal_e_s_bbs_kk() -> None:
    assert C_SKI(f)(x)(y) == f(y)(x)  # S (B B S) (K K) f x y = f y x


def test_mockingbird_e_sii() -> None:
    assert M_SKI(x) == x(x)  # S I I x = x x


# --- Redução passo a passo -------------------------------------------------

def shown(source: str) -> list[str]:
    return [show(expr) for expr in trace(parse(source))]


def test_parse_ignora_espacos_e_associa_a_esquerda() -> None:
    assert parse("S(KS)K") == parse("S (K S) K") == (("S", ("K", "S")), "K")
    assert show(parse("SKKx")) == "S K K x"


def test_parse_rejeita_parenteses_desbalanceados() -> None:
    for bad in ["(SK", "SK)", "()", "S+K"]:
        with pytest.raises(ValueError):
            parse(bad)


def test_trace_de_i_igual_skk() -> None:
    assert shown("SKKx") == [
        "S K K x",
        "K x (K x)",
        "x",
    ]


def test_trace_de_b_igual_s_ks_k() -> None:
    assert shown("S(KS)Kfgx") == [
        "S (K S) K f g x",
        "K S f (K f) g x",
        "S (K f) g x",
        "K f x (g x)",
        "f (g x)",
    ]


def test_cardinal_so_com_s_e_k() -> None:
    # C = S (S (K B) S) (K K), com B = S (K S) K expandido.
    only_s_and_k = "S(S(K(S(KS)K))S)(KK)"
    assert set(only_s_and_k) <= set("SK()")
    assert normal_form(parse(only_s_and_k + "fxy")) == parse("fyx")


def test_forma_normal_nao_tem_passo() -> None:
    assert step(parse("f(gx)")) is None
    assert step(parse("SK")) is None  # S sem argumentos suficientes


def test_omega_sii_sii_nao_termina() -> None:
    # M M = S I I (S I I): a reescrita nunca chega à forma normal.
    with pytest.raises(RecursionError):
        normal_form(parse("SII(SII)"), max_steps=200)
