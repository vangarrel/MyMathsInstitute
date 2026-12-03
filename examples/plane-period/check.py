"""Compare exact constant terms by repeated Laurent multiplication."""

from collections import defaultdict
from math import factorial


def constant_terms(exponents, max_degree):
    coefficients = {(0, 0): 1}
    terms = [1]
    for _ in range(max_degree):
        product = defaultdict(int)
        for (i, j), coefficient in coefficients.items():
            for dx, dy in exponents:
                product[i + dx, j + dy] += coefficient
        coefficients = product
        terms.append(coefficients.get((0, 0), 0))
    return terms


def main():
    monomials = [(1, 0), (0, 1), (-1, -1)]
    original = constant_terms(monomials, 9)
    modified = constant_terms(monomials + [(8, 8)], 9)
    print("m  CT(W^m)  CT(V^m)")
    for m, (w, v) in enumerate(zip(original, modified)):
        expected = factorial(m) // factorial(m // 3) ** 3 if m % 3 == 0 else 0
        if w != expected or v != w + (9 if m == 9 else 0):
            raise ValueError(f"Coefficient mismatch in degree {m}: W={w}, V={v}")
        print(f"{m}  {w}  {v}")


if __name__ == "__main__":
    main()
