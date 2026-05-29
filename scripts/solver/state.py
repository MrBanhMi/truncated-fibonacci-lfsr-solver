from sage.all import *

from .reduction import reduce_basis


def build_q_vectors(coeffs, modulus, d):
    n = len(coeffs)
    R = Zmod(modulus)

    q = []
    for i in range(n):
        row = [R(0)] * n
        row[i] = R(1)
        q.append(vector(R, row))

    for j in range(n, d):
        qj = vector(R, [0] * n)
        for i in range(n):
            qj += R(coeffs[i]) * q[j - n + i]
        q.append(qj)

    return q


def build_kannan_lattice(coeffs, modulus, ys, ell):
    n = len(coeffs)
    d = len(ys)
    q = build_q_vectors(coeffs, modulus, d)

    low = 1 << ell
    half = 1 << (ell - 1)

    gammas = []
    for j in range(n, d):
        s_y = sum(ZZ(q[j][i]) * ZZ(ys[i]) for i in range(n))
        s_q = sum(ZZ(q[j][i]) for i in range(n))
        b_j = low * (ZZ(ys[j]) - s_y)
        u_j = s_q - 1
        gamma_j = half * u_j - b_j
        gammas.append(gamma_j % modulus)

    rows = []
    rows.append([half] + [0] * n + gammas)

    for i in range(n):
        row = [0] * (d + 1)
        row[1 + i] = 1
        for idx, j in enumerate(range(n, d)):
            row[1 + n + idx] = ZZ(q[j][i])
        rows.append(row)

    for idx in range(d - n):
        row = [0] * (d + 1)
        row[1 + n + idx] = modulus
        rows.append(row)

    return matrix(ZZ, rows), q


def verify_full_sequence(hatz, ys, q, modulus, ell):
    low = 1 << ell
    half = 1 << (ell - 1)
    d = len(ys)
    n = len(q[0])

    z = [ZZ(v) + half for v in hatz]
    if not all(0 <= zi < low for zi in z):
        return None

    vals = [low * ZZ(ys[i]) + z[i] for i in range(d)]

    for j in range(n, d):
        lhs = sum(ZZ(q[j][i]) * vals[i] for i in range(n)) - vals[j]
        if lhs % modulus != 0:
            return None

    return vals


def recover_full_observed_sequence(coeffs, modulus, ys, ell, d,
                                   reduction, block_size, bkz_timeout=None):
    d = min(d, len(ys))
    if d <= len(coeffs):
        raise ValueError("d must be larger than n.")

    print(f"[*] Recovering low bits from d={d} observed outputs")
    B, q = build_kannan_lattice(coeffs, modulus, ys[:d], ell)
    half = 1 << (ell - 1)
    Bred = reduce_basis(
        B, reduction=reduction, block_size=block_size, bkz_timeout=bkz_timeout
    )

    for row in Bred.rows():
        row = [ZZ(c) for c in row]
        if abs(row[0]) != half:
            continue
        if row[0] < 0:
            row = [-c for c in row]

        vals = verify_full_sequence(row[1:], ys[:d], q, modulus, ell)
        if vals is not None:
            print("[*] Recovered full observed sequence")
            return vals

    raise ValueError("Could not recover the hidden low bits.")


def rewind_sequence(observed_vals, coeffs, modulus, n, steps):
    seq = list(map(ZZ, observed_vals))
    if len(seq) < n:
        raise ValueError("Need at least n recovered full values to rewind.")

    c0 = ZZ(coeffs[0])
    if gcd(c0, modulus) != 1:
        raise ValueError("c0 is not invertible modulo m; direct rewind is not possible.")

    inv_c0 = inverse_mod(c0, modulus)

    for _ in range(steps):
        target = seq[n - 1]
        tail = sum(ZZ(coeffs[j]) * seq[j - 1] for j in range(1, n))
        prev = (target - tail) * inv_c0 % modulus
        seq = [prev] + seq

    return seq


def generate_sequence(initial_state, coeffs, modulus, count):
    seq = list(map(ZZ, initial_state))
    n = len(coeffs)
    while len(seq) < count:
        i = len(seq) - n
        seq.append(sum(ZZ(coeffs[j]) * seq[i + j] for j in range(n)) % modulus)
    return seq


def verify_initial_state(initial_state, observed_vals, start_index, coeffs, modulus):
    seq = generate_sequence(initial_state, coeffs, modulus, start_index + len(observed_vals))
    return seq[start_index:start_index + len(observed_vals)] == list(map(ZZ, observed_vals))


def truncate_high_bits(seq, ell):
    low = 1 << ell
    return [ZZ(a) // low for a in seq]
