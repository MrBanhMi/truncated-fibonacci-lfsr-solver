from sage.all import ZZ, ceil

from .utils import factorization_to_modulus, normalize_factorization, parse_int


def choose_lattice_params(n, k, h, r=None, t=None, margin=16):
    base = ceil(2 * n * k / h)

    if r is None and t is None:
        r = t = ZZ(base + margin)
    elif r is None:
        r = ZZ(t)
    elif t is None:
        t = ZZ(r)

    return int(r), int(t), int(base)


def estimate_lattice_parameters(n, k, h, r=None, t=None, margin=0, verbose=True):
    user_selected = r is not None or t is not None
    r, t, base = choose_lattice_params(n, k, h, r=r, t=t, margin=margin)
    needed = r + t - 1

    if verbose:
        print(f"[*] Gaussian-heuristic base r=t={base}; selected r={r}, t={t}")
        print(f"[*] Need at least r+t-1 = {needed} truncated outputs.")
        if not user_selected and margin == 0:
            print(
                "[!] margin=0 uses the heuristic threshold exactly. "
                "For CTF solving, try a positive margin such as 8, 16, or 32 if recovery fails."
            )

    return {
        "r": r,
        "t": t,
        "base": base,
        "needed": needed,
        "margin": int(margin),
    }


def warn_about_output_count(ys, r, t):
    needed = r + t - 1
    if len(ys) < needed:
        print(f"[!] Only {len(ys)} outputs were provided.")
        print(f"[!] Need at least r+t-1 = {needed} values for stable annihilating-polynomial search.")
    else:
        print(f"[*] Output count is sufficient for r+t-1: {len(ys)} >= {needed}")


def validate_truncated_outputs(ys, h):
    if h <= 0:
        raise ValueError("--h must be positive.")

    upper = ZZ(1) << h
    bad = [(i, y) for i, y in enumerate(ys) if y < 0 or y >= upper]
    if bad:
        i, y = bad[0]
        raise ValueError(f"Invalid truncated output y[{i}]={y}; expected 0 <= y_i < 2^h = {upper}.")


def validate_known_modulus_bits(modulus, k):
    actual = ZZ(modulus).nbits()
    if actual != k:
        print(f"[!] Warning: k should be ceil(log2 m) = {actual}, but --k={k}.")


def normalize_outputs(outputs):
    return [ZZ(y) for y in outputs]


def normalize_coeffs(coeffs):
    if coeffs is None:
        return None
    return [ZZ(c) for c in coeffs]


def validate_basic_parameters(n, k, h, ell, verbose=True):
    if n <= 0:
        raise ValueError("n must be positive.")
    if k <= 0:
        raise ValueError("k must be positive.")
    if h <= 0:
        raise ValueError("h must be positive.")
    if ell <= 0:
        raise ValueError("ell must be positive.")
    if verbose and k != h + ell:
        print(f"[!] Warning: k != h + ell ({k} != {h} + {ell})")


def prepare_outputs(n, k, h, ell, outputs, verbose=True):
    validate_basic_parameters(n, k, h, ell, verbose=verbose)
    ys = normalize_outputs(outputs)
    if len(ys) <= n:
        raise ValueError("Need more than n outputs for state recovery.")
    validate_truncated_outputs(ys, h)
    return ys


def resolve_known_modulus(modulus=None, factors=None, k=None, verbose=True):
    factors = normalize_factorization(factors)
    modulus_from_factors = factorization_to_modulus(factors) if factors else None
    modulus = parse_int(modulus) if modulus is not None else None

    if modulus is not None and factors is None and not modulus.is_prime():
        raise ValueError(
            "Composite modulus detected. Please provide factors with the odd prime-power "
            "factorization; this solver does not factor m automatically."
        )
    if modulus is not None and factors is not None and modulus != modulus_from_factors:
        raise ValueError(f"modulus={modulus} does not match factorization product {modulus_from_factors}.")
    if modulus is None and modulus_from_factors is not None:
        modulus = modulus_from_factors
    if modulus is None:
        raise ValueError("A known modulus or factorization is required.")
    if verbose and k is not None:
        validate_known_modulus_bits(modulus, k)

    return modulus, factors


def choose_and_report_lattice_parameters(n, k, h, outputs, r=None, t=None,
                                         margin=0, verbose=True):
    params = estimate_lattice_parameters(n, k, h, r=r, t=t, margin=margin, verbose=verbose)
    if verbose:
        warn_about_output_count(outputs, params["r"], params["t"])
    return params
