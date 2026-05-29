#!/usr/bin/env python3
"""
Experimental symbolic state recovery for one arbitrary hidden bit block.

This script demonstrates the known-modulus, known-coefficients step after the
recurrence has already been recovered. It is useful for testing masks where the
unknown bits are not necessarily the low bits.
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

# Number of future masked outputs used by the symbolic lattice.
D = 30

# Try "bkz" if flatter is not installed.
REDUCTION = "flatter+bkz"
BKZ_BLOCK = 10
BKZ_TIMEOUT = 600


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
        poly = R.irreducible_element(N, algorithm="random")
        if all(c != 0 for c in poly.coefficients(sparse=False)):
            break

    coeffs = [(-ZZ(c)) % modulus for c in poly.list()[:-1]]
    seed = random_state(modulus, N)
    return modulus, coeffs, seed, poly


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


def build_recovery_lattice(equations, z_vars, modulus):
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
    lattice = build_recovery_lattice(equations, z_vars, modulus)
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


def main():
    modulus, coeffs, seed, characteristic_poly = sample_instance()

    # We observe states starting at a_N, then rewind by N steps at the end.
    full = generate_sequence(seed, coeffs, modulus, 2 * N + D)
    observed = full[N : 2 * N + D]

    known_values = []
    hidden_values = []
    for value in observed:
        known, hidden = split_masked_value(value)
        known_values.append(known)
        hidden_values.append(hidden)

    known_first = known_values[:N]
    known_future = known_values[N:]

    print(f"[*] modulus bits = {ZZ(modulus).nbits()}")
    print(f"[*] hidden offset = {HIDDEN_OFFSET}, hidden width = {HIDDEN_WIDTH}")
    print(f"[*] recovery equations d = {D}")
    print(f"[*] characteristic polynomial = {characteristic_poly}")

    observed_state, hidden_first = recover_observed_state(
        known_first,
        known_future,
        coeffs,
        modulus,
        d=D,
    )
    recovered_seed = rewind_state(observed_state, coeffs, modulus, steps=N)

    if recovered_seed != list(map(ZZ, seed)):
        raise AssertionError("recovered seed does not match the original seed")

    print("[+] recovered hidden block values for the observed state")
    print("[+] recovered the initial seed")


if __name__ == "__main__":
    main()
