from sage.all import *

from .polynomials import eta_to_poly_ZZ
from .reduction import reduce_basis


def build_known_modulus_lattice(ys, modulus, ell, r, t):
    assert r + t - 1 <= len(ys)

    low = 1 << ell
    dim = t + r
    B = matrix(ZZ, dim, dim)

    for i in range(t):
        B[i, i] = modulus

    for i in range(r):
        for j in range(t):
            B[t + i, j] = low * ZZ(ys[i + j])
        B[t + i, t + i] = low

    return B


def collect_annihilating_polys_known_modulus(ys, modulus, ell, r, t, rows=32,
                                             reduction="bkz", block_size=20,
                                             bkz_timeout=None):
    print(f"[*] Building known-modulus lattice: r={r}, t={t}, dim={r + t}")
    B = build_known_modulus_lattice(ys, modulus, ell, r, t)
    Bred = reduce_basis(
        B, reduction=reduction, block_size=block_size, bkz_timeout=bkz_timeout
    )

    low = 1 << ell
    polys = []
    seen = set()

    for row in Bred.rows()[:rows]:
        tail = [ZZ(c) for c in row[t:]]
        if all(c == 0 for c in tail):
            continue
        if any(c % low != 0 for c in tail):
            continue

        eta = [c // low for c in tail]
        content = gcd([abs(c) for c in eta if c != 0])
        if content > 1:
            eta = [c // content for c in eta]

        F = eta_to_poly_ZZ(eta)
        if F is None:
            continue
        key = tuple(F.list())
        if key not in seen:
            polys.append(F)
            seen.add(key)

    print(f"[*] Collected {len(polys)} candidate annihilating polynomials")
    return polys


def build_unknown_modulus_lattice(ys, h, r, t):
    assert r + t - 1 <= len(ys)

    dim = t + r
    B = matrix(ZZ, dim, dim)

    for i in range(t):
        B[i, i] = 1 << h

    for i in range(r):
        for j in range(t):
            B[t + i, j] = ZZ(ys[i + j])
        B[t + i, t + i] = 1

    return B


def collect_annihilating_polys_unknown_modulus(ys, h, r, t, rows=32,
                                               reduction="bkz", block_size=20,
                                               bkz_timeout=None):
    print(f"[*] Building unknown-modulus lattice: r={r}, t={t}, dim={r + t}")
    B = build_unknown_modulus_lattice(ys, h, r, t)
    Bred = reduce_basis(
        B, reduction=reduction, block_size=block_size, bkz_timeout=bkz_timeout
    )

    polys = []
    seen = set()

    for row in Bred.rows()[:rows]:
        eta = [ZZ(c) for c in row[t:]]
        if all(c == 0 for c in eta):
            continue

        content = gcd([abs(c) for c in eta if c != 0])
        if content > 1:
            eta = [c // content for c in eta]

        F = eta_to_poly_ZZ(eta)
        if F is None:
            continue
        key = tuple(F.list())
        if key not in seen:
            polys.append(F)
            seen.add(key)

    print(f"[*] Collected {len(polys)} candidate annihilating polynomials")
    return polys

