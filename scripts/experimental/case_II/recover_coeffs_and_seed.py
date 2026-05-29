#!/usr/bin/env python3
"""
Experimental Case II attack for one arbitrary hidden bit block.

This script demonstrates the known-modulus, unknown-coefficients case when the
hidden bits are one contiguous block, not necessarily the low bits:

    a_i = Y_i + 2^s z_i, 0 <= z_i < 2^w.

Because the modulus is known and odd, the coefficient-recovery lattice can
normalize the public part by multiplying Y_i by 2^(-s) modulo m. After that,
the unknown error is again the small variable z_i.
"""

import random as py_random
import sys
from pathlib import Path

from sage.all import *


def find_repo_root():
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "solver" / "reduction.py").exists():
            return parent

    cwd = Path.cwd().resolve()
    if (cwd / "scripts" / "solver" / "reduction.py").exists():
        return cwd

    raise RuntimeError("could not locate the repository root")


REPO_ROOT = find_repo_root()
sys.path.insert(0, str(REPO_ROOT))

from scripts.solver.reduction import reduce_basis


# LFSR parameters.
N = 24
K = 60

# One contiguous hidden bit block.
# LSB 20 bits:    HIDDEN_OFFSET = 0
# middle 20 bits: HIDDEN_OFFSET = 20
# MSB 20 bits:    HIDDEN_OFFSET = K - HIDDEN_WIDTH
HIDDEN_WIDTH = 20
HIDDEN_OFFSET = 20

# Safety margin for the annihilating-polynomial lattice dimensions.
MARGIN = 16

# Number of future masked outputs used by the symbolic state-recovery lattice.
D = 30

# Reduction settings. Try reduction="lll" if flatter is not installed.
REDUCTION = "flatter+bkz"
BKZ_BLOCK = 10
BKZ_TIMEOUT = 600
POLY_ROWS = 24


KNOWN_WIDTH = K - HIDDEN_WIDTH
SHIFT = 1 << HIDDEN_OFFSET
HIDDEN_BOUND = 1 << HIDDEN_WIDTH
HIDDEN_MASK = ((1 << HIDDEN_WIDTH) - 1) << HIDDEN_OFFSET
KNOWN_MASK = ((1 << K) - 1) ^ HIDDEN_MASK


def split_masked_value(value):
    known = ZZ(int(value) & KNOWN_MASK)
    hidden = ZZ((int(value) & HIDDEN_MASK) >> HIDDEN_OFFSET)
    assert ZZ(value) == known + SHIFT * hidden
    return known, hidden


def random_state(modulus, n=N):
    rng = py_random.SystemRandom()
    return [ZZ(rng.randrange(0, int(modulus))) for _ in range(n)]


def generate_sequence(initial_state, coeffs, modulus, count):
    seq = list(map(ZZ, initial_state))
    n = len(coeffs)

    while len(seq) < count:
        i = len(seq) - n
        seq.append(sum(ZZ(coeffs[j]) * seq[i + j] for j in range(n)) % modulus)

    return seq


def sample_instance():
    modulus = random_prime((ZZ(1) << K) - 1, lbound=ZZ(1) << (K - 1), proof=False)

    F = GF(modulus)
    R = PolynomialRing(F, "x")
    while True:
        characteristic_poly = R.irreducible_element(N, algorithm="random")
        if all(c != 0 for c in characteristic_poly.coefficients(sparse=False)):
            break

    coeffs = [(-ZZ(c)) % modulus for c in characteristic_poly.list()[:-1]]
    seed = random_state(modulus, N)
    return modulus, coeffs, seed, characteristic_poly


def build_known_modulus_lattice(known_values, modulus, r, t):
    """
    Build the Case II lattice after shifting the hidden block down.

    If a_i = Y_i + 2^s z_i, multiply by 2^(-s) modulo m:

        2^(-s) a_i = 2^(-s) Y_i + z_i (mod m).

    The hidden variable z_i is bounded by 2^w, so the diagonal scale is 2^w.
    """
    dim = r + t
    B = matrix(ZZ, dim, dim)

    inv_shift = inverse_mod(ZZ(SHIFT), ZZ(modulus))
    normalized = [(ZZ(v) * inv_shift) % modulus for v in known_values]

    for i in range(t):
        B[i, i] = modulus

    for i in range(r):
        for j in range(t):
            B[t + i, j] = normalized[i + j]
        B[t + i, t + i] = HIDDEN_BOUND

    return B


def recover_annihilating_polys(known_values, modulus, r, t):
    lattice = build_known_modulus_lattice(known_values, modulus, r, t)
    reduced = reduce_basis(
        lattice,
        reduction=REDUCTION,
        block_size=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
    )

    annihilating = []
    for row in reduced.rows()[:POLY_ROWS]:
        tail = [ZZ(x) for x in row[t:]]
        if all(x == 0 for x in tail):
            continue
        if any(x % HIDDEN_BOUND != 0 for x in tail):
            continue

        eta = [x // HIDDEN_BOUND for x in tail]
        content = gcd([abs(x) for x in eta if x != 0])
        if content > 1:
            eta = [x // content for x in eta]
        annihilating.append(eta)

    if len(annihilating) < 2:
        raise ValueError("not enough candidate annihilating polynomials")

    return annihilating


def recover_coefficients(annihilating, modulus):
    R = PolynomialRing(GF(modulus), "x")
    polys = [R(eta) for eta in annihilating]

    g = polys[0]
    for p in polys[1:]:
        g = g.gcd(p)

    g = g.monic()
    if g.degree() != N:
        raise ValueError(f"expected degree {N}, got {g.degree()}")

    coeffs = [(-ZZ(c)) % modulus for c in g.list()[:-1]]
    return g, coeffs


def build_symbolic_equations(known_first, known_future, coeffs, modulus, d):
    z_vars = PolynomialRing(
        GF(modulus),
        ", ".join(f"z{i}" for i in range(N, 2 * N)),
    ).gens()

    inv_shift = inverse_mod(ZZ(SHIFT), ZZ(modulus))
    current_state = [known_first[i] + SHIFT * z_vars[i] for i in range(N)]

    equations = []
    for k in range(d):
        new_poly = sum(ZZ(coeffs[i]) * current_state[i] for i in range(N))
        equation = (new_poly - known_future[k]) * inv_shift
        equations.append(equation)
        current_state = current_state[1:] + [new_poly]

    return z_vars, equations


def build_state_lattice(equations, z_vars, modulus):
    rows = []
    for equation in equations:
        rows.append(
            [equation.monomial_coefficient(var) for var in z_vars]
            + [equation.constant_coefficient()]
        )

    A = Matrix(ZZ, rows).T
    return block_matrix([[modulus, 0], [A, 1]])


def verify_observed_state(observed_state, known_first, known_future, coeffs, modulus):
    generated = generate_sequence(observed_state, coeffs, modulus, N + len(known_future))
    known_generated = [split_masked_value(v)[0] for v in generated]
    return (
        known_generated[:N] == list(map(ZZ, known_first))
        and known_generated[N:] == list(map(ZZ, known_future))
    )


def recover_observed_state(known_first, known_future, coeffs, modulus, d=D):
    z_vars, equations = build_symbolic_equations(
        known_first,
        known_future[:d],
        coeffs,
        modulus,
        d,
    )
    lattice = build_state_lattice(equations, z_vars, modulus)
    reduced = reduce_basis(
        lattice,
        reduction=REDUCTION,
        block_size=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
    )

    for row in reduced.rows():
        row = [ZZ(v) for v in row]
        if abs(row[-1]) != 1:
            continue

        hidden_first = [v * row[-1] for v in row[d:-1]]
        if not all(0 <= v < HIDDEN_BOUND for v in hidden_first):
            continue

        observed_state = [
            (ZZ(known_first[i]) + SHIFT * hidden_first[i]) % modulus
            for i in range(N)
        ]

        if verify_observed_state(observed_state, known_first, known_future[:d], coeffs, modulus):
            return observed_state, hidden_first

    raise ValueError("could not recover the hidden block values")


def rewind_state(current_state, coeffs, modulus, steps=N):
    state = list(map(ZZ, current_state))
    c0_inv = inverse_mod(ZZ(coeffs[0]), ZZ(modulus))
    n = len(coeffs)

    for _ in range(steps):
        known_part = sum(ZZ(coeffs[j]) * state[j - 1] for j in range(1, n))
        previous = ((state[n - 1] - known_part) * c0_inv) % modulus
        state = [previous] + state[:-1]

    return state


def choose_lattice_dimensions():
    r = ceil(2 * N * K / KNOWN_WIDTH) + MARGIN
    t = r
    return ZZ(r), ZZ(t)


def main():
    modulus, coeffs, seed, characteristic_poly = sample_instance()
    r, t = choose_lattice_dimensions()
    needed = r + t - 1

    # We observe outputs starting at a_N, then rewind by N steps at the end.
    full = generate_sequence(seed, coeffs, modulus, N + needed + 50)
    observed = full[N:]

    known_values = []
    for value in observed:
        known, _hidden = split_masked_value(value)
        known_values.append(known)

    print(f"[*] modulus bits = {ZZ(modulus).nbits()}")
    print(f"[*] hidden offset = {HIDDEN_OFFSET}, hidden width = {HIDDEN_WIDTH}")
    print(f"[*] r = t = {r}")
    print(f"[*] need at least {needed} masked outputs")
    print(f"[*] characteristic polynomial = {characteristic_poly}")

    annihilating = recover_annihilating_polys(known_values, modulus, r, t)
    recovered_poly, recovered_coeffs = recover_coefficients(annihilating, modulus)

    if recovered_coeffs != list(map(ZZ, coeffs)):
        raise AssertionError("recovered coefficients do not match the original coefficients")

    print("[+] recovered the characteristic polynomial")
    print(f"[+] {recovered_poly}")
    print("[+] recovered the feedback coefficients")

    known_first = known_values[:N]
    known_future = known_values[N:]
    observed_state, _hidden_first = recover_observed_state(
        known_first,
        known_future,
        recovered_coeffs,
        modulus,
        d=D,
    )
    recovered_seed = rewind_state(observed_state, recovered_coeffs, modulus, steps=N)

    if recovered_seed != list(map(ZZ, seed)):
        raise AssertionError("recovered seed does not match the original seed")

    print("[+] recovered hidden block values for the observed state")
    print("[+] recovered the initial seed")


if __name__ == "__main__":
    main()
