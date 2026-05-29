import random as py_random
import sys
from pathlib import Path

from sage.all import *


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.lsb_truncated_fibonacci_lfsr_solver import (
    estimate_lattice_parameters,
    factorization_to_modulus,
    format_factorization,
    generate_sequence,
    parse_factorization,
    solve_auto_from_outputs,
    truncate_high_bits,
)


class FibonacciLFSR:
    """
    a_i = 2^ell * y_i + z_i.
    """
    def __init__(self, n, k, h, ell, modulus, coeffs, initial_state, factors=None):
        if h + ell != k:
            raise ValueError(f"expected h + ell = k, got {h} + {ell} != {k}")
        if len(coeffs) != n:
            raise ValueError("coefficient count must equal n")
        if len(initial_state) != n:
            raise ValueError("initial state length must equal n")

        self.n = int(n)
        self.k = int(k)
        self.h = int(h)
        self.ell = int(ell)
        self.modulus = ZZ(modulus)
        self.coeffs = [ZZ(c) % self.modulus for c in coeffs]
        self.initial_state = [ZZ(a) % self.modulus for a in initial_state]
        self.factors = factors

    @staticmethod
    def _bits(k=21, h=None, ell=8):
        k = int(k)
        if h is None and ell is None:
            raise ValueError("provide at least h or ell")
        if h is None:
            ell = int(ell)
            h = k - ell
        elif ell is None:
            h = int(h)
            ell = k - h
        else:
            h = int(h)
            ell = int(ell)

        if h <= 0 or ell <= 0:
            raise ValueError("h and ell must be positive")
        if h + ell != k:
            raise ValueError(f"expected h + ell = k, got {h} + {ell} != {k}")
        return k, h, ell

    @staticmethod
    def _rng(seed):
        return py_random.Random(int(seed))

    @staticmethod
    def _near_prime(k, offset_bits, rng):
        upper = ZZ(1) << int(k)
        lower = upper - (ZZ(1) << int(offset_bits))
        width = int(upper - lower)
        if width <= 4:
            raise ValueError("near-power interval is too small to sample comfortably")

        for _ in range(1000):
            offset = rng.randrange(2, width)
            candidate = upper - offset
            p = ZZ(previous_prime(candidate))
            if lower < p < upper:
                return p

        p = ZZ(previous_prime(upper))
        if lower < p < upper:
            return p
        raise ValueError("could not find a prime in the requested near-power interval")

    @staticmethod
    def _random_unit(rng, modulus):
        modulus_int = int(modulus)
        while True:
            x = ZZ(rng.randrange(1, modulus_int))
            if gcd(x, modulus) == 1:
                return x

    @staticmethod
    def _random_vector(rng, length, modulus, nonzero=False):
        modulus_int = int(modulus)
        while True:
            vals = [ZZ(rng.randrange(0, modulus_int)) for _ in range(length)]
            if not nonzero or any(v != 0 for v in vals):
                return vals

    @staticmethod
    def _characteristic_poly_from_coeffs(coeffs, ring):
        x = ring.gen()
        return x ** len(coeffs) - sum(ring(coeffs[i]) * x**i for i in range(len(coeffs)))

    @classmethod
    def _irreducibility_primes(cls, modulus, factors=None):
        modulus = ZZ(modulus)
        if factors is not None:
            return sorted({ZZ(p) for p, _ in factors})
        if modulus.is_prime():
            return [modulus]
        return []

    @classmethod
    def _coeffs_are_irreducible(cls, coeffs, modulus, factors=None):
        primes = cls._irreducibility_primes(modulus, factors)
        if not primes:
            return True

        for p in primes:
            R = PolynomialRing(GF(p), "x")
            if not cls._characteristic_poly_from_coeffs(coeffs, R).is_irreducible():
                return False
        return True

    @classmethod
    def _random_coeffs(cls, rng, n, modulus, factors=None, irreducible=True,
                       max_poly_attempts=10000):
        n = int(n)
        for _ in range(int(max_poly_attempts)):
            coeffs = [cls._random_unit(rng, modulus)]
            coeffs.extend(cls._random_vector(rng, n - 1, modulus))
            if not irreducible or cls._coeffs_are_irreducible(coeffs, modulus, factors):
                return coeffs

        raise ValueError("could not sample an irreducible characteristic polynomial; try another seed or set irreducible=False")

    @classmethod
    def random_prime(cls, n=4, k=21, h=None, ell=8, seed=1,
                     offset_bits=None, irreducible=True, max_poly_attempts=10000):
        k, h, ell = cls._bits(k=k, h=h, ell=ell)
        rng = cls._rng(seed)
        offset_bits = ell if offset_bits is None else int(offset_bits)
        modulus = cls._near_prime(k, offset_bits, rng)
        coeffs = cls._random_coeffs(
            rng, n, modulus,
            irreducible=irreducible,
            max_poly_attempts=max_poly_attempts,
        )
        initial_state = cls._random_vector(rng, int(n), modulus, nonzero=True)
        return cls(n, k, h, ell, modulus, coeffs, initial_state)

    @classmethod
    def random_composite(cls, n=4, h=None, ell=8, seed=1, factors=None,
                         irreducible=True, max_poly_attempts=10000):
        rng = cls._rng(seed)
        if factors is None:
            p = ZZ(next_prime(rng.randrange(80, 160) | 1))
            q = ZZ(next_prime(rng.randrange(80, 160) | 1))
            while q == p:
                q = ZZ(next_prime(rng.randrange(80, 180) | 1))
            factors = [(p, 2), (q, 1)]
        elif isinstance(factors, str):
            factors = parse_factorization(factors)
        else:
            factors = [(ZZ(p), int(e)) for p, e in factors]

        modulus = factorization_to_modulus(factors)
        k = int(ZZ(modulus).nbits())
        if h is None:
            h = k - int(ell)
        ell = k - int(h) if ell is None else int(ell)
        k, h, ell = cls._bits(k=k, h=h, ell=ell)

        coeffs = cls._random_coeffs(
            rng, n, modulus,
            factors=factors,
            irreducible=irreducible,
            max_poly_attempts=max_poly_attempts,
        )
        initial_state = cls._random_vector(rng, int(n), modulus, nonzero=True)
        return cls(n, k, h, ell, modulus, coeffs, initial_state, factors=factors)

    def characteristic_polynomial(self, ring=None):
        if ring is None:
            ring = PolynomialRing(Zmod(self.modulus), "x")
        return self._characteristic_poly_from_coeffs(self.coeffs, ring)

    def characteristic_coefficients(self):
        return [(-c) % self.modulus for c in self.coeffs] + [ZZ(1)]

    def has_irreducible_characteristic_polynomial(self):
        return self._coeffs_are_irreducible(self.coeffs, self.modulus, self.factors)

    def sequence(self, count):
        return generate_sequence(self.initial_state, self.coeffs, self.modulus, int(count))

    def outputs(self, count):
        return truncate_high_bits(self.sequence(count), self.ell)

    def describe(self, output_count):
        print(f"[*] Public data: n={self.n}, k={self.k}, h={self.h}, ell={self.ell}, outputs={output_count}")
        print(f"[*] Hidden modulus: {self.modulus}")
        if self.factors is not None:
            print(f"[*] Hidden factorization: {format_factorization(self.factors)}")
        print(f"[*] Hidden feedback coefficients: {self.coeffs}")
        print(f"[*] Hidden characteristic coefficients: {self.characteristic_coefficients()}")
        print(f"[*] Hidden initial state: {self.initial_state}")


def print_result(result):
    case = result["case"]
    show_modulus = case in ("III", "III-known-coeffs")
    show_factorization = show_modulus and "modulus_factorization" in result
    show_feedback = case in ("II", "III")
    show_state = True

    print("\n[+] Case:", result["case"])
    if show_modulus:
        print("[+] Modulus recovered:", result["modulus"])
    
    if show_factorization:
        print("[+] Modulus factorization recovered:", format_factorization(result["modulus_factorization"]))

    if show_feedback and "feedback_coefficients" in result:
        coeffs = [ZZ(c) for c in result["feedback_coefficients"]]
        print("[+] Feedback coefficients recovered:", coeffs)
        print("[+] Characteristic coefficients recovered:", result["characteristic_coefficients"])

    if show_state and "initial_state" in result:
        print("[+] Initial state recovered:", result["initial_state"])

def assert_result(result, lfsr):
    if ZZ(result["modulus"]) != ZZ(lfsr.modulus):
        raise AssertionError("recovered modulus does not match ground truth")

    recovered_coeffs = [ZZ(c) % lfsr.modulus for c in result["feedback_coefficients"]]
    if len(recovered_coeffs) != lfsr.n:
        raise AssertionError("recovered feedback coefficient count does not match n")

    check_count = max(64, 3 * lfsr.n + 16)
    seq = lfsr.sequence(check_count)
    for i in range(check_count - lfsr.n):
        lhs = seq[i + lfsr.n] % lfsr.modulus
        rhs = sum(recovered_coeffs[j] * seq[i + j] for j in range(lfsr.n)) % lfsr.modulus
        if lhs != rhs:
            raise AssertionError("recovered feedback coefficients do not reproduce the generated sequence")

    if recovered_coeffs != list(map(ZZ, lfsr.coeffs)):
        print("[!] Recovered coefficients differ from the generator coefficients,")
        print("[!] but they reproduce the generated sequence. The sampled sequence may have a smaller minimal recurrence.")

    if list(map(ZZ, result["initial_state"])) != list(map(ZZ, lfsr.initial_state)):
        raise AssertionError("recovered initial state does not match ground truth")

# use for prime modulus cases
PRIME_N = 4
PRIME_K = 21
PRIME_H = None
PRIME_ELL = 8
PRIME_OFFSET_BITS = None

# use for composite modulus cases
COMPOSITE_N = 4
COMPOSITE_H = None
COMPOSITE_ELL = 8
COMPOSITE_FACTORS = None

IRREDUCIBLE = True
MAX_POLY_ATTEMPTS = 10000

CASE_II_MARGIN = 16
CASE_III_MARGIN = 24
CASE_I_OUTPUTS = 24
CASE_II_OUTPUTS = 80
CASE_III_OUTPUTS = 90

POLY_ROWS = 24
MAX_RESULTANTS = 8
REDUCTION = "bkz" # or "lll+bkz" or "flatter+bkz"
BKZ_BLOCK = 10
BKZ_TIMEOUT = None
SOLVER_VERBOSE = False


def choose_rt(lfsr, margin):
    return estimate_lattice_parameters(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        margin=margin,
        verbose=False,
    )


def output_count(default_count, minimum):
    return max(default_count, minimum)


def prime_lfsr(seed):
    return FibonacciLFSR.random_prime(
        n=PRIME_N,
        k=PRIME_K,
        h=PRIME_H,
        ell=PRIME_ELL,
        seed=seed,
        offset_bits=PRIME_OFFSET_BITS,
        irreducible=IRREDUCIBLE,
        max_poly_attempts=MAX_POLY_ATTEMPTS,
    )


def composite_lfsr(seed):
    return FibonacciLFSR.random_composite(
        n=COMPOSITE_N,
        h=COMPOSITE_H,
        ell=COMPOSITE_ELL,
        seed=seed,
        factors=COMPOSITE_FACTORS,
        irreducible=IRREDUCIBLE,
        max_poly_attempts=MAX_POLY_ATTEMPTS,
    )


def demo1():
    print("=" * 72)
    print("[demo1] Case I: known modulus and known feedback coefficients")
    print("=" * 72)

    lfsr = prime_lfsr(seed=101)
    d = max(16, lfsr.n + 8)
    count = output_count(CASE_I_OUTPUTS, d)
    ys = lfsr.outputs(count)
    lfsr.describe(len(ys))
    print("[*] Solver call: known modulus + known feedback coefficients")

    result = solve_auto_from_outputs(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        ell=lfsr.ell,
        outputs=ys,
        modulus=lfsr.modulus,
        coeffs=lfsr.coeffs,
        d=d,
        reduction=REDUCTION,
        bkz_block=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
        verbose=SOLVER_VERBOSE,
    )
    print_result(result)
    assert_result(result, lfsr)
    print("[+] demo1 succeeded.\n")
    return result


def demo2():
    print("=" * 72)
    print("[demo2] Case II: known modulus, unknown feedback coefficients")
    print("=" * 72)

    lfsr = prime_lfsr(seed=102)
    params = choose_rt(lfsr, CASE_II_MARGIN)
    d = max(20, lfsr.n + 8)
    count = output_count(CASE_II_OUTPUTS, max(params["needed"] + 10, d))
    ys = lfsr.outputs(count)
    lfsr.describe(len(ys))
    print("[*] Solver call: known modulus, unknown feedback coefficients")

    result = solve_auto_from_outputs(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        ell=lfsr.ell,
        outputs=ys,
        modulus=lfsr.modulus,
        r=params["r"],
        t=params["t"],
        d=d,
        margin=CASE_II_MARGIN,
        poly_rows=POLY_ROWS,
        reduction=REDUCTION,
        bkz_block=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
        verbose=SOLVER_VERBOSE,
    )
    print_result(result)
    assert_result(result, lfsr)
    print("[+] demo2 succeeded.\n")
    return result


def demo3():
    print("=" * 72)
    print("[demo3] Case III: unknown modulus and unknown feedback coefficients")
    print("=" * 72)

    lfsr = prime_lfsr(seed=103)
    params = choose_rt(lfsr, CASE_III_MARGIN)
    d = max(20, lfsr.n + 8)
    count = output_count(CASE_III_OUTPUTS, max(params["needed"] + 10, d))
    ys = lfsr.outputs(count)
    lfsr.describe(len(ys))
    print("[*] Solver call: unknown modulus + unknown feedback coefficients")

    result = solve_auto_from_outputs(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        ell=lfsr.ell,
        outputs=ys,
        near_power=lfsr.k,
        near_side="below",
        modulus_offset_bits=PRIME_OFFSET_BITS or lfsr.ell,
        r=params["r"],
        t=params["t"],
        margin=CASE_III_MARGIN,
        d=d,
        poly_rows=POLY_ROWS,
        max_resultants=MAX_RESULTANTS,
        reduction=REDUCTION,
        bkz_block=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
        verbose=SOLVER_VERBOSE,
    )
    print_result(result)
    assert_result(result, lfsr)
    print("[+] demo3 succeeded.\n")
    return result


def demo4():
    print("=" * 72)
    print("[demo4] Case I over an odd composite modulus")
    print("=" * 72)

    lfsr = composite_lfsr(seed=104)
    d = max(16, lfsr.n + 8)
    count = output_count(CASE_I_OUTPUTS, d)
    ys = lfsr.outputs(count)
    lfsr.describe(len(ys))
    print("[*] Solver call: composite known modulus + known feedback coefficients")

    result = solve_auto_from_outputs(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        ell=lfsr.ell,
        outputs=ys,
        modulus=lfsr.modulus,
        factors=lfsr.factors,
        coeffs=lfsr.coeffs,
        d=d,
        reduction=REDUCTION,
        bkz_block=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
        verbose=SOLVER_VERBOSE,
    )
    print_result(result)
    assert_result(result, lfsr)
    print("[+] demo4 succeeded.\n")
    return result


def demo5():
    print("=" * 72)
    print("[demo5] Case II over an odd composite modulus")
    print("=" * 72)

    lfsr = composite_lfsr(seed=105)
    params = choose_rt(lfsr, CASE_II_MARGIN)
    d = max(20, lfsr.n + 8)
    count = output_count(CASE_II_OUTPUTS, max(params["needed"] + 10, d))
    ys = lfsr.outputs(count)
    lfsr.describe(len(ys))
    print("[*] Solver call: composite known modulus, unknown feedback coefficients")

    result = solve_auto_from_outputs(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        ell=lfsr.ell,
        outputs=ys,
        modulus=lfsr.modulus,
        factors=lfsr.factors,
        r=params["r"],
        t=params["t"],
        d=d,
        margin=CASE_II_MARGIN,
        poly_rows=POLY_ROWS,
        reduction=REDUCTION,
        bkz_block=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
        verbose=SOLVER_VERBOSE,
    )
    print_result(result)
    assert_result(result, lfsr)
    print("[+] demo5 succeeded.\n")
    return result


def demo6():
    print("=" * 72)
    print("[demo6] Known feedback coefficients, unknown prime modulus")
    print("=" * 72)

    lfsr = prime_lfsr(seed=106)
    params = choose_rt(lfsr, CASE_III_MARGIN)
    d = max(20, lfsr.n + 8)
    count = output_count(CASE_III_OUTPUTS, max(params["needed"] + 10, d))
    ys = lfsr.outputs(count)
    lfsr.describe(len(ys))
    print("[*] Solver call: known feedback coefficients, unknown modulus")

    result = solve_auto_from_outputs(
        n=lfsr.n,
        k=lfsr.k,
        h=lfsr.h,
        ell=lfsr.ell,
        outputs=ys,
        coeffs=lfsr.coeffs,
        near_power=lfsr.k,
        near_side="below",
        modulus_offset_bits=PRIME_OFFSET_BITS or lfsr.ell,
        r=params["r"],
        t=params["t"],
        margin=CASE_III_MARGIN,
        d=d,
        poly_rows=POLY_ROWS,
        max_resultants=MAX_RESULTANTS,
        reduction=REDUCTION,
        bkz_block=BKZ_BLOCK,
        bkz_timeout=BKZ_TIMEOUT,
        verbose=SOLVER_VERBOSE,
    )
    print_result(result)
    assert_result(result, lfsr)
    print("[+] demo6 succeeded.\n")
    return result


def parse_cli(argv):
    return argv[0] if argv else "all"


def print_usage():
    print("Usage:")
    print("  python3 demo.py [1|2|3|4|5|6|composite|all]")


def run_demo(which="all"):
    selected = str(which).lower()
    aliases = {
        "1": demo1,
        "case1": demo1,
        "2": demo2,
        "case2": demo2,
        "3": demo3,
        "case3": demo3,
        "4": demo4,
        "case1-composite": demo4,
        "5": demo5,
        "case2-composite": demo5,
        "6": demo6,
        "known-coeffs": demo6,
    }

    if selected == "all":
        return [demo1(), demo2(), demo3(), demo4(), demo5(), demo6()]
    if selected == "composite":
        return [demo4(), demo5()]
    if selected in ("help", "-h", "--help"):
        print_usage()
        return None
    if selected in aliases:
        return aliases[selected]()

    raise ValueError("unknown demo; use 1, 2, 3, 4, 5, 6, composite, or all")


if __name__ == "__main__":
    run_demo(parse_cli(sys.argv[1:]))
