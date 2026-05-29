import json
import time

from sage.all import ZZ, matrix


def run_flatter(B):
    import re
    from shutil import which
    from subprocess import check_output

    if which("flatter") is None:
        raise RuntimeError(
            "flatter executable was not found in PATH. "
            "Build https://github.com/keeganryan/flatter and add it to PATH, "
            "or use reduction='lll'."
        )

    encoded = "[[" + "]\n[".join(" ".join(map(str, row)) for row in B) + "]]"
    raw = check_output(["flatter"], input=encoded.encode())
    entries = [ZZ(int(x)) for x in re.findall(rb"-?\d+", raw)]

    expected = B.nrows() * B.ncols()
    if len(entries) != expected:
        raise RuntimeError(
            f"flatter returned {len(entries)} integers, but the matrix needs {expected} entries."
        )

    return matrix(ZZ, B.nrows(), B.ncols(), entries)


def run_reduction_step(name, func):
    print(f"[*] Starting {name}")
    start = time.perf_counter()
    try:
        result = func()
    except Exception:
        elapsed = time.perf_counter() - start
        print(f"[!] {name} failed after {format_seconds(elapsed)}")
        raise
    elapsed = time.perf_counter() - start
    print(f"[*] Finished {name} in {format_seconds(elapsed)}")
    return result


def format_seconds(seconds):
    seconds = float(seconds)
    if seconds < 1:
        return f"{seconds * 1000:.1f} ms"
    if seconds < 60:
        return f"{seconds:.2f} s"
    minutes, rest = divmod(seconds, 60)
    if minutes < 60:
        return f"{int(minutes)}m {rest:.1f}s"
    hours, minutes = divmod(minutes, 60)
    return f"{int(hours)}h {int(minutes)}m {rest:.1f}s"


def run_bkz(B, block_size, timeout=None):
    if timeout is None or timeout <= 0:
        return B.BKZ(block_size=block_size)

    import subprocess
    import sys

    payload = {
        "block_size": int(block_size),
        "rows": [[str(c) for c in row] for row in B.rows()],
    }
    print(f"[*] Running BKZ in isolated subprocess with timeout={timeout}s")
    worker = r"""
import json
import sys
from sage.all import *

payload = json.loads(sys.stdin.read())
rows = [[ZZ(c) for c in row] for row in payload["rows"]]
B = matrix(ZZ, rows)
Bred = B.BKZ(block_size=int(payload["block_size"]))
sys.stdout.write(json.dumps({
    "rows": [[str(c) for c in row] for row in Bred.rows()]
}))
"""

    try:
        completed = subprocess.run(
            [sys.executable, "-c", worker],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=float(timeout),
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"isolated BKZ timed out after {timeout} seconds") from exc

    if completed.returncode != 0:
        stderr = completed.stderr.strip()
        if len(stderr) > 1000:
            stderr = stderr[-1000:]
        raise RuntimeError(f"isolated BKZ exited with code {completed.returncode}: {stderr}")

    try:
        data = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        stdout = completed.stdout.strip()
        if len(stdout) > 1000:
            stdout = stdout[-1000:]
        raise RuntimeError(f"isolated BKZ returned invalid output: {stdout}") from exc

    rows = [[ZZ(c) for c in row] for row in data["rows"]]
    return matrix(ZZ, rows)


def normalize_reduction(reduction, block_size):
    if isinstance(block_size, str):
        legacy_mode = block_size.strip().lower()
        requested_mode = "bkz" if reduction is None else str(reduction).strip().lower()
        if requested_mode != "bkz":
            raise ValueError("Use reduction for string modes; bkz_block should be an integer block size.")
        return legacy_mode, 20

    mode = "bkz" if reduction is None else str(reduction).strip().lower()
    mode = mode.replace("-", "+").replace("_", "+").replace(" ", "")

    aliases = {
        "ll": "lll",
        "fl": "flatter",
        "fl+fl": "flatter+flatter",
        "fl+flatter": "flatter+flatter",
        "flatter+fl": "flatter+flatter",
        "fl+lll": "flatter+lll",
        "fl+bkz": "flatter+bkz",
        "lll+flatter": "flatter+lll",
        "bkz+lll": "lll+bkz",
        "bkz+flatter": "flatter+bkz",
    }
    mode = aliases.get(mode, mode)

    return mode, int(block_size)


def reduce_basis(B, reduction="bkz", block_size=None, bkz_timeout=None):
    if block_size is None:
        if isinstance(reduction, str):
            block_size = 20
        else:
            block_size = reduction
            reduction = "bkz"

    mode, numeric_block_size = normalize_reduction(reduction, block_size)

    if mode in ("flatter", "fl"):
        return run_reduction_step("flatter", lambda: run_flatter(B))

    if mode in ("flatter+flatter",):
        Bred = run_reduction_step("flatter pass 1", lambda: run_flatter(B))
        return run_reduction_step("flatter pass 2", lambda: run_flatter(Bred))

    if mode in ("flatter+lll",):
        Bred = run_reduction_step("flatter", lambda: run_flatter(B))
        return run_reduction_step("LLL", lambda: Bred.LLL())

    if mode in ("flatter+bkz",):
        if numeric_block_size <= 0:
            raise ValueError("reduction='flatter+bkz' requires bkz_block > 0.")
        Bred = run_reduction_step("flatter", lambda: run_flatter(B))
        try:
            return run_reduction_step(
                f"BKZ-{numeric_block_size}",
                lambda: run_bkz(Bred, numeric_block_size, timeout=bkz_timeout),
            )
        except Exception as exc:
            print(f"[!] BKZ failed after flatter ({exc}); falling back to LLL")
            return run_reduction_step("LLL fallback", lambda: Bred.LLL())

    if mode in ("lll", "ll"):
        return run_reduction_step("LLL", lambda: B.LLL())

    if mode in ("lll+bkz",):
        if numeric_block_size <= 0:
            raise ValueError("reduction='lll+bkz' requires bkz_block > 0.")
        Bred = run_reduction_step("LLL", lambda: B.LLL())
        try:
            return run_reduction_step(
                f"BKZ-{numeric_block_size}",
                lambda: run_bkz(Bred, numeric_block_size, timeout=bkz_timeout),
            )
        except Exception as exc:
            print(f"[!] BKZ failed after LLL ({exc}); returning LLL basis")
            return Bred

    if mode == "bkz":
        if numeric_block_size <= 0:
            return run_reduction_step("LLL", lambda: B.LLL())
        try:
            return run_reduction_step(
                f"BKZ-{numeric_block_size}",
                lambda: run_bkz(B, numeric_block_size, timeout=bkz_timeout),
            )
        except Exception as exc:
            print(f"[!] BKZ failed ({exc}); falling back to LLL")
            return run_reduction_step("LLL fallback", lambda: B.LLL())

    raise ValueError(
        "reduction must be one of: 'lll', 'bkz', 'lll+bkz', "
        "'flatter', 'flatter+flatter', 'flatter+lll', 'flatter+bkz'."
    )
