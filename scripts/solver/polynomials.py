from sage.all import *

from .utils import format_factorization


def eta_to_poly_ZZ(eta):
    R = PolynomialRing(ZZ, "x")
    x = R.gen()

    coeffs = [ZZ(c) for c in eta]
    while coeffs and coeffs[-1] == 0:
        coeffs.pop()

    if len(coeffs) <= 1:
        return None

    F = sum(coeffs[i] * x**i for i in range(len(coeffs)))
    if F.leading_coefficient() < 0:
        F = -F
    return F


def feedback_coeffs_to_characteristic_poly_ZZ(coeffs):
    R = PolynomialRing(ZZ, "x")
    x = R.gen()
    return x ** len(coeffs) - sum(ZZ(coeffs[i]) * x**i for i in range(len(coeffs)))


def feedback_coeffs_to_characteristic_coeffs(coeffs, modulus):
    modulus = ZZ(modulus)
    return [(-ZZ(c)) % modulus for c in coeffs] + [ZZ(1)]


def recover_characteristic_poly_prime(polys, modulus, n):
    if not ZZ(modulus).is_prime():
        raise NotImplementedError(
            "Coefficient recovery for composite moduli requires prime-power lifting and CRT. "
            "This tool currently implements prime-modulus coefficient recovery only."
        )

    R = PolynomialRing(GF(modulus), "x")
    reduced = []

    for F in polys:
        G = R([GF(modulus)(c) for c in F.list()])
        if G != 0 and G.degree() >= n:
            reduced.append(G.monic())

    if not reduced:
        raise ValueError("No non-zero annihilating polynomial survived modulo m.")

    for i in range(len(reduced)):
        g = reduced[i]
        for F in reduced:
            h = g.gcd(F)
            if h.degree() >= n:
                g = h.monic()
            if g.degree() == n:
                print("[*] Recovered degree-n characteristic polynomial")
                return g

    for i in range(len(reduced)):
        for j in range(i + 1, len(reduced)):
            g = reduced[i].gcd(reduced[j])
            if g.degree() == n:
                print("[*] Recovered degree-n characteristic polynomial")
                return g.monic()

    raise ValueError("Could not recover a degree-n characteristic polynomial.")


def characteristic_to_feedback_coeffs(f, modulus, n):
    return [(-ZZ(f[i])) % modulus for i in range(n)]


def characteristic_coeffs_to_feedback_coeffs(coeffs, modulus, n):
    return [(-ZZ(coeffs[i])) % modulus for i in range(n)]


def characteristic_coeffs_to_string(coeffs, modulus):
    R = PolynomialRing(Zmod(modulus), "x")
    return str(R([ZZ(c) for c in coeffs]))


def remainder_coeffs_mod(F, f_coeffs, modulus, length):
    R = PolynomialRing(Zmod(modulus), "x")
    A = R([ZZ(c) for c in F.list()])
    f = R([ZZ(c) for c in f_coeffs])
    _, rem = A.quo_rem(f)
    return [ZZ(rem[i]) % modulus for i in range(length)]


def lift_equation_block(F, f_coeffs, p, current_modulus, next_modulus, n):
    R_next = PolynomialRing(Zmod(next_modulus), "x")
    A = R_next([ZZ(c) for c in F.list()])
    f = R_next([ZZ(c) for c in f_coeffs])
    q, rem = A.quo_rem(f)

    rem_coeffs = [ZZ(rem[i]) % next_modulus for i in range(n)]
    if any(c % current_modulus != 0 for c in rem_coeffs):
        return None

    Fp = GF(p)
    R_p = PolynomialRing(Fp, "x")
    x = R_p.gen()
    f0 = R_p([Fp(ZZ(c)) for c in f_coeffs])
    q0 = R_p([Fp(ZZ(c)) for c in q.list()])
    target = R_p([Fp((c // current_modulus) % p) for c in rem_coeffs])

    basis_remainders = []
    for i in range(n):
        _, rem_i = (q0 * x**i).quo_rem(f0)
        basis_remainders.append([rem_i[j] for j in range(n)])

    rows = []
    rhs = []
    for j in range(n):
        rows.append([basis_remainders[i][j] for i in range(n)])
        rhs.append(target[j])

    return rows, rhs


def solve_lift_delta(polys, f_coeffs, p, current_modulus, next_modulus, n):
    Fp = GF(p)
    rows = []
    rhs = []
    solution = None
    used = 0

    for F in polys:
        block = lift_equation_block(F, f_coeffs, p, current_modulus, next_modulus, n)
        if block is None:
            continue

        block_rows, block_rhs = block
        trial_rows = rows + block_rows
        trial_rhs = rhs + block_rhs

        try:
            trial_solution = matrix(Fp, trial_rows).solve_right(vector(Fp, trial_rhs))
        except (ArithmeticError, ValueError):
            continue

        rows = trial_rows
        rhs = trial_rhs
        solution = trial_solution
        used += 1

    if solution is None:
        raise ValueError(f"Could not lift the characteristic polynomial modulo {next_modulus}.")

    print(f"[*] Lifted one prime-power level using {used} annihilating polynomial(s)")
    return [ZZ(solution[i]) % p for i in range(n)]


def recover_characteristic_poly_prime_power(polys, p, e, n):
    p = ZZ(p)
    e = int(e)
    print(f"[*] Recovering characteristic polynomial modulo {p}^{e}")

    f_mod_p = recover_characteristic_poly_prime(polys, p, n)
    f_coeffs = [ZZ(f_mod_p[i]) % p for i in range(n)] + [ZZ(1)]
    current_modulus = p

    for _ in range(1, e):
        next_modulus = current_modulus * p
        delta = solve_lift_delta(polys, f_coeffs, p, current_modulus, next_modulus, n)
        f_coeffs = [(ZZ(f_coeffs[i]) + current_modulus * delta[i]) % next_modulus for i in range(n)] + [ZZ(1)]
        current_modulus = next_modulus

    return f_coeffs


def recover_characteristic_poly_composite(polys, factors, n):
    if not factors:
        raise ValueError("Composite coefficient recovery requires an explicit factorization.")

    moduli = [ZZ(p) ** int(e) for p, e in factors]
    modulus = prod(moduli)
    per_factor_coeffs = []

    print(f"[*] Recovering characteristic polynomial modulo odd composite m={modulus}")
    print(f"[*] Factorization: {format_factorization(factors)}")

    for (p, e), pe in zip(factors, moduli):
        coeffs_pe = recover_characteristic_poly_prime_power(polys, p, e, n)
        per_factor_coeffs.append(coeffs_pe)
        print(f"[*] Recovered characteristic polynomial modulo {pe}")

    combined = []
    for i in range(n + 1):
        residues = [coeffs[i] for coeffs in per_factor_coeffs]
        combined.append(ZZ(CRT_list(residues, moduli)) % modulus)

    combined[n] = ZZ(1)
    print("[*] Combined prime-power solutions with CRT")
    return combined
