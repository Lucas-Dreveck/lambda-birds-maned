"""Demo ao vivo: lógica, números e recursão só com funções de um argumento.

    python demo.py              # tudo em sequência
    python demo.py --pausa      # espera Enter entre as seções
    python demo.py --secao 6    # só uma seção (1 a 7)

Cada exemplo é impresso como `código  →  resultado`, e o código mostrado é
exatamente o que roda (via eval).
"""

import argparse
import sys
from collections.abc import Callable
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from lambda_birds import birds, church_bool, church_num, fundamentos, recursion, ski  # noqa: E402
from lambda_birds.symbolic import variables  # noqa: E402

WIDTH = 72

# Tudo o que os exemplos podem usar, sem prefixo de módulo.
NAMESPACE: dict[str, object] = {}
for module in (fundamentos, birds, ski, church_bool, church_num, recursion):
    NAMESPACE.update({k: v for k, v in vars(module).items() if not k.startswith("_")})
NAMESPACE.update(zip("abfgxyz", variables("a b f g x y z")))


def title(number: int, text: str) -> None:
    print()
    print("═" * WIDTH)
    print(f" {number}. {text}")
    print("═" * WIDTH)


def subtitle(text: str) -> None:
    print(f"\n── {text}")


def note(text: str) -> None:
    print(f"   # {text}")


def example(code: str) -> None:
    """Roda `code` e imprime o resultado; loops infinitos viram mensagem."""
    try:
        result = repr(eval(code, NAMESPACE))
    except RecursionError:
        result = "RecursionError: nunca termina (a pilha estourou)"
    print(f"   {code:<40} →  {result}")


def show_trace(source: str, max_steps: int = 12, stop_at_head: str | None = None) -> None:
    steps = ski.trace(ski.parse(source), max_steps)
    for i, expr in enumerate(steps):
        print(f"   {i:>2}  {ski.show(expr)}")
        if stop_at_head is not None and ski.head(expr) == stop_at_head:
            break


# --- Seções -----------------------------------------------------------------

def section_1() -> None:
    title(1, "Fundamentos: abstração, aplicação e currying")
    note("λx. x + 1          →  lambda x: x + 1")
    note("λa.λb. a + b       →  lambda a: lambda b: a + b")
    note("f a b              →  f(a)(b)")
    example("succ(41)")
    example("add(2)(3)")
    example("add10(5)")
    example("curry(add_pair)(2)(3)")
    example("uncurry(add)(2, 3)")


def section_2() -> None:
    title(2, "Os pássaros (Smullyan, To Mock a Mockingbird)")
    note("a, b, f, g, x, y, z são variáveis livres: não reduzem, só aparecem")
    laws = {
        "I": "I(x)", "K": "K(x)(y)", "KI": "KI(x)(y)", "M": "M(x)", "W": "W(x)(y)",
        "C": "C(f)(x)(y)", "B": "B(f)(g)(x)", "T": "T(x)(f)", "S": "S(x)(y)(z)",
    }
    for bird in birds.CATALOG:
        subtitle(f"{bird.letter} = {bird.term}   {bird.name}")
        note(bird.analogy)
        example(laws[bird.letter])
    note("* Kite não é um nome do livro; veio depois, da comunidade de PF")
    subtitle("Relações entre pássaros")
    example("W(I)(x)")
    example("C(K)(a)(b)")
    example("C(I)(x)(f)")
    subtitle("O Mockingbird ouvindo o próprio nome: M M = M M = ...")
    example("M(M)")


def section_3() -> None:
    title(3, "Cálculo SKI: S e K bastam")
    example("S(K)(K)(x)")
    example("S(K(S))(K)(f)(g)(x)")
    example("S(B_SKI(B_SKI)(S))(K(K))(f)(x)(y)")
    subtitle("I = S K K, passo a passo")
    show_trace("SKKx")
    subtitle("B = S (K S) K, passo a passo")
    show_trace("S(KS)Kfgx")
    subtitle("C só com S e K: S (S (K (S (K S) K)) S) (K K)")
    show_trace("S(S(K(S(KS)K))S)(KK)fxy")


def section_4() -> None:
    title(4, "Booleanos de Church: TRUE = K, FALSE = KI")
    example("TRUE(a)(b)")
    example("FALSE(a)(b)")
    example("to_bool(TRUE)")
    subtitle("Tabela-verdade")
    def row(cells: list[str]) -> str:
        left, right = (" ".join(f"{c:>5}" for c in part) for part in (cells[:2], cells[2:]))
        return f"   {left}   │ {right}"

    print(row(["p", "q", "NOT p", "AND", "OR"]))
    for p, q in product([church_bool.TRUE, church_bool.FALSE], repeat=2):
        values = [p, q, church_bool.NOT(p), church_bool.AND(p)(q), church_bool.OR(p)(q)]
        print(row([str(church_bool.to_bool(v)) for v in values]))
    subtitle("Os operadores já estavam no aviário")
    example("M(TRUE)(FALSE) is OR(TRUE)(FALSE)")
    example("to_bool(C(TRUE))")
    example("IF(TRUE)('sim')('não')")
    subtitle("Avaliação estrita: o IF comum roda os dois ramos")
    evaluated: list[str] = []
    NAMESPACE["say"] = lambda word: evaluated.append(word) or word
    for code in ["IF(TRUE)(say('então'))(say('senão'))",
                 "LAZY_IF(TRUE)(lambda: say('então'))(lambda: say('senão'))"]:
        evaluated.clear()
        example(code)
        note(f"ramos avaliados: {', '.join(evaluated)}")


def section_5() -> None:
    title(5, "Numerais de Church: n = aplicar f, n vezes")
    example("ZERO(f)(x)")
    example("THREE(f)(x)")
    example("SUCC(THREE)(f)(x)")
    example("to_int(THREE)")
    example("to_int(ADD(TWO)(THREE))")
    example("to_int(MUL(TWO)(THREE))")
    example("to_int(POW(TWO)(THREE))")
    example("to_int(PRED(THREE))")
    example("to_bool(IS_ZERO(ZERO))")
    subtitle("Mais pássaros disfarçados")
    example("ZERO is FALSE")
    example("MUL is B")
    example("POW is T")
    example("S(B)(TWO)(f)(x)")


def section_6() -> None:
    title(6, "Recursão sem nomes: Y e Z")
    note("Y = λf.(λx.f (x x)) (λx.f (x x))")
    subtitle("Python avalia o argumento antes: x x, x x, x x, ...")
    example("Y(fact_step)")
    subtitle("Em ordem normal (de fora para dentro), Y f se desdobra em f (...)")
    show_trace("S(K(SII))(S(S(KS)K)(K(SII)))f", max_steps=20, stop_at_head="f")
    subtitle("Z adia o x x com λv. x x v")
    note("Z = λf.(λx.f (λv.x x v)) (λx.f (λv.x x v))")
    example("[factorial(n) for n in range(7)]")
    example("to_int(FACT(from_int(5)))")
    example("[to_int(FIB(from_int(n))) for n in range(11)]")
    subtitle("Mesmo com Z, o IF estrito nunca para")
    example("Z(FACT_STEP_STRICT_IF)(THREE)")


def section_7() -> None:
    title(7, "Recursão limitada: o @unroll(n) do Maned")
    note("n cópias do passo; a mais interna devolve o argumento (é o I)")
    example("unroll(5, count_step)(0)")
    example("unroll(3, count_step)(0)")
    subtitle("Sempre termina, mas n pequeno dá resposta errada, sem erro")
    example("unroll(3, fact_step)(6)")
    example("unroll(10, fact_step)(6)")
    example("factorial(6)")
    subtitle("Recursão limitada é um numeral de Church: unroll(n, f) = n f I")
    example("unroll(3, f) == THREE(f)(I)")
    example("THREE(count_step)(I)(0)")
    note("Linguagem total: sem Y, todo programa termina, mas não é Turing-completa")


SECTIONS: list[Callable[[], None]] = [
    section_1, section_2, section_3, section_4, section_5, section_6, section_7,
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pausa", action="store_true", help="espera Enter entre as seções")
    parser.add_argument("--secao", type=int, choices=range(1, len(SECTIONS) + 1),
                        help="roda só uma seção")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # λ e ═ mesmo com saída redirecionada

    chosen = [SECTIONS[args.secao - 1]] if args.secao else SECTIONS
    for i, section in enumerate(chosen):
        section()
        if args.pausa and i < len(chosen) - 1:
            input("\n   [Enter] próxima seção ")
    print()


if __name__ == "__main__":
    main()
