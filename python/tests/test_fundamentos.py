from lambda_birds.fundamentos import add, add10, add_pair, apply, curry, succ, uncurry


def test_abstracao_e_aplicacao() -> None:
    # (λx. x + 1) 41 = 42
    assert succ(41) == 42
    assert apply(succ, 41) == 42


def test_currying_aplica_um_argumento_por_vez() -> None:
    # (λa.λb. a + b) 2 3 = 5
    assert add(2)(3) == 5


def test_aplicacao_parcial_gera_closure() -> None:
    assert add10(5) == 15
    # O valor fixado fica guardado no closure da função interna.
    assert add10.__closure__ is not None
    assert add10.__closure__[0].cell_contents == 10


def test_curry_e_uncurry_sao_inversas() -> None:
    assert curry(add_pair)(2)(3) == add_pair(2, 3)
    assert uncurry(add)(2, 3) == add(2)(3)
    assert uncurry(curry(add_pair))(4, 5) == 9
