from sage.all import *

from .polynomials import feedback_coeffs_to_characteristic_poly_ZZ


def modulus_bounds(near_power, offset_bits, near_side):
    side = near_side.lower()
    if side in ("below", "upper"):
        return (1 << near_power) - (1 << offset_bits), 1 << near_power
    if side in ("above", "lower"):
        return 1 << near_power, (1 << near_power) + (1 << offset_bits)
    if side in ("around", "both"):
        return (1 << near_power) - (1 << offset_bits), (1 << near_power) + (1 << offset_bits)
    raise ValueError("near_side must be one of: below, above, around")


def recover_modulus_from_resultants(polys, n, lower, upper, max_resultants=12):
    vals = []

    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            rij = ZZ(polys[i].resultant(polys[j]))
            if rij != 0:
                vals.append(abs(rij))
                print(f"[*] resultant #{len(vals)}: {vals[-1].nbits()} bits")
            if len(vals) >= max_resultants:
                break
        if len(vals) >= max_resultants:
            break

    if not vals:
        raise ValueError("No non-zero resultants were found.")

    G = vals[0]
    for v in vals[1:]:
        G = gcd(G, v)

    print(f"[*] gcd(resultants) has {G.nbits()} bits")

    candidates = []
    print("[*] Factoring gcd(resultants) to search for modulus candidates")
    for p, _ in factor(G):
        p = ZZ(p)
        if lower < p < upper:
            candidates.append(p)

    root_data = ZZ(G).nth_root(n, truncate_mode=True)
    root = root_data[0] if isinstance(root_data, tuple) else root_data
    if lower < root < upper:
        candidates.append(ZZ(root))

    candidates = sorted(set(candidates))
    if not candidates:
        raise ValueError("No modulus candidates matched the requested interval.")

    print(f"[*] Modulus candidates: {candidates}")
    return candidates, G


def recover_modulus_from_known_characteristic(polys, coeffs, lower, upper, max_resultants=12):
    f = feedback_coeffs_to_characteristic_poly_ZZ(coeffs)
    vals = []

    print("[*] Computing resultants against the known characteristic polynomial")
    for G in polys:
        rij = ZZ(f.resultant(G))
        if rij == 0:
            continue
        vals.append(abs(rij))
        print(f"[*] resultant #{len(vals)}: {vals[-1].nbits()} bits")
        if len(vals) >= max_resultants:
            break

    if not vals:
        raise ValueError("No non-zero resultants were found.")

    H = vals[0]
    for v in vals[1:]:
        H = gcd(H, v)

    print(f"[*] gcd(resultants) has {H.nbits()} bits")

    candidates = []
    print("[*] Factoring gcd(resultants) to search for modulus candidates")
    for p, _ in factor(H):
        p = ZZ(p)
        if lower < p < upper:
            candidates.append(p)

    candidates = sorted(set(candidates))
    if not candidates:
        raise ValueError("No modulus candidates matched the requested interval.")

    print(f"[*] Modulus candidates: {candidates}")
    return candidates, H
