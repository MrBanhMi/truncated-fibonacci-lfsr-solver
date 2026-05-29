import json
import re
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from sage.all import Integer, ZZ


def parse_int(value):
    return ZZ(int(str(value), 0))


def parse_factorization(text):
    """
    Parse an explicit odd factorization.

    Accepted examples:
        [(3,2),(5,1)]
        3:2,5:1
        3^2,5^1
        3^2*5
    """
    if ":" not in text and "(" not in text and "[" not in text:
        terms = [term.strip() for term in re.split(r"[*,]", text) if term.strip()]
        if terms:
            factors = []
            for term in terms:
                match = re.fullmatch(r"(0x[0-9a-fA-F]+|\d+)(?:\^(\d+))?", term)
                if match is None:
                    break
                p = parse_int(match.group(1))
                e = int(match.group(2) or 1)
                factors.append((p, e))
            else:
                return normalize_factorization(factors)

    nums = re.findall(r"0x[0-9a-fA-F]+|\d+", text)
    if len(nums) == 0 or len(nums) % 2 != 0:
        raise ValueError("factorization must contain pairs (p,e), for example: [(3,2),(5,1)]")

    combined = {}
    for i in range(0, len(nums), 2):
        p = parse_int(nums[i])
        e = int(parse_int(nums[i + 1]))

        if p == 2:
            raise ValueError("only odd composite moduli are supported")
        if not p.is_prime():
            raise ValueError(f"factor {p} is not prime")
        if e <= 0:
            raise ValueError("prime-power exponents must be positive")

        combined[p] = combined.get(p, 0) + e

    return sorted((ZZ(p), int(e)) for p, e in combined.items())


def normalize_factorization(factors):
    if factors is None:
        return None
    if isinstance(factors, str):
        return parse_factorization(factors)

    combined = {}
    for pair in factors:
        if len(pair) != 2:
            raise ValueError("factorization must contain pairs (p,e)")
        p = ZZ(pair[0])
        e = int(pair[1])

        if p == 2:
            raise ValueError("only odd composite moduli are supported")
        if not p.is_prime():
            raise ValueError(f"factor {p} is not prime")
        if e <= 0:
            raise ValueError("prime-power exponents must be positive")

        combined[p] = combined.get(p, 0) + e

    return sorted((ZZ(p), int(e)) for p, e in combined.items())


def factorization_to_modulus(factors):
    modulus = ZZ(1)
    for p, e in factors:
        modulus *= ZZ(p) ** int(e)
    return modulus


def format_factorization(factors):
    return " * ".join(f"{p}^{e}" if e != 1 else str(p) for p, e in factors)


def read_ints(path):
    text = Path(path).read_text(encoding="utf-8")
    tokens = re.findall(r"[-+]?(?:0x[0-9a-fA-F]+|\d+)", text)
    return [parse_int(tok) for tok in tokens]


def write_json(path, data):
    def convert(obj):
        if isinstance(obj, (Integer,)):
            return int(obj)
        if isinstance(obj, list):
            return [convert(x) for x in obj]
        if isinstance(obj, tuple):
            return [convert(x) for x in obj]
        if isinstance(obj, dict):
            return {k: convert(v) for k, v in obj.items()}
        return obj

    Path(path).write_text(json.dumps(convert(data), indent=2), encoding="utf-8")


def call_with_optional_output(func, verbose, *args, **kwargs):
    if verbose:
        return func(*args, **kwargs)

    with redirect_stdout(StringIO()):
        return func(*args, **kwargs)
