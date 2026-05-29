from sage.all import *
import sys
from pathlib import Path
from pwn import *
from tqdm import trange

for parent in Path(__file__).resolve().parents:
    if (parent / "scripts" / "lsb_truncated_fibonacci_lfsr_solver.py").exists():
        REPO_ROOT = parent
        break
else:
    raise RuntimeError("could not locate the repository root")
sys.path.insert(0, str(REPO_ROOT))

from scripts.lsb_truncated_fibonacci_lfsr_solver import (
    estimate_lattice_parameters,
    solve_auto_from_outputs
)

# Challenge parameters.
N = 32
K = 60
ELL = 24
H = K - ELL
MARGIN = 48
BLOCK_SIZE = 5
BKZ_TIMEOUT = 600
print(
    f"[*] Challenge parameters: N={N}, K={K}, H={H}, ELL={ELL}, "
    f"MARGIN={MARGIN}, BLOCK_SIZE={BLOCK_SIZE}, BKZ_TIMEOUT={BKZ_TIMEOUT}"
)

# connection parameters
CHALL_DIR = Path(__file__).resolve().parents[1] / "chall"
io = process(["python3", str(CHALL_DIR / "chall.py")], cwd=str(CHALL_DIR))

# get hints function
def collect_hints(io, count):
    ys = []

    for _ in trange(count):
        io.sendlineafter(b">>> ", b"2")
        io.recvuntil(b"Next value:")
        ys.append(ZZ(int(io.recvline().strip())))

    return ys

# choose number of hints: number of hints = r + t - 1
params = estimate_lattice_parameters(n=N, k=K, h=H, margin=MARGIN, verbose=False)
r = params["r"]
t = params["t"]
needed = params["needed"]
print(f"[*] {r = }, {t = }, {needed = }")

# hints
ys = collect_hints(io, needed)
print(f"[*] Collected {len(ys)} hints")

# attack
print("[*] Starting attack...")
result = solve_auto_from_outputs(
    n=N,
    k=K,
    h=H,
    ell=ELL,
    outputs=ys,
    start_index=N,
    margin=MARGIN,
    reduction="flatter+bkz",
    near_power=K,
    near_side="below",
    modulus_offset_bits=20,
    bkz_block=BLOCK_SIZE,
    bkz_timeout=BKZ_TIMEOUT,
    verbose=True,
)

answer = result["initial_state_sum_mod_m"]
print(f"[*] Computed answer: {answer}")

io.sendlineafter(b">>> ", b"1")
io.sendlineafter(b"Enter your answer: ", str(answer).encode())
print(io.recvline().decode())

"""
[*] Challenge parameters: N=32, K=60, H=36, ELL=24, MARGIN=48, BLOCK_SIZE=5, BKZ_TIMEOUT=600
[+] Starting local process 'python3': pid 18452
[*] r = 155, t = 155, needed = 309
100%|████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 309/309 [00:00<00:00, 3846.09it/s]
[*] Collected 309 hints
[*] Starting attack...
[*] Selected Case III: modulus and feedback coefficients are unknown.
[*] Gaussian-heuristic base r=t=107; selected r=155, t=155
[*] Need at least r+t-1 = 309 truncated outputs.
[*] Output count is sufficient for r+t-1: 309 >= 309
[*] Searching modulus in interval (1152921504605798400, 1152921504606846976)
[*] Building unknown-modulus lattice: r=155, t=155, dim=310
[*] Starting flatter
[*] Finished flatter in 1m 6.6s
[*] Starting BKZ-5
[*] Running BKZ in isolated subprocess with timeout=600.0s
[*] Finished BKZ-5 in 11.64 s
[*] Collected 32 candidate annihilating polynomials
[*] resultant #1: 4707 bits
[*] resultant #2: 4695 bits
[*] resultant #3: 4691 bits
[*] resultant #4: 4740 bits
[*] resultant #5: 4701 bits
[*] resultant #6: 4732 bits
[*] resultant #7: 4777 bits
[*] resultant #8: 4761 bits
[*] resultant #9: 4752 bits
[*] resultant #10: 4748 bits
[*] resultant #11: 4715 bits
[*] resultant #12: 4733 bits
[*] gcd(resultants) has 1920 bits
[*] Factoring gcd(resultants) to search for modulus candidates
[*] Modulus candidates: [1152921504606743999]
[*] Trying modulus candidate: 1152921504606743999
[*] Recovered degree-n characteristic polynomial
[*] Recovering low bits from d=64 observed outputs
[*] Starting flatter
[*] Finished flatter in 698.0 ms
[*] Starting BKZ-5
[*] Running BKZ in isolated subprocess with timeout=600.0s
[*] Finished BKZ-5 in 839.2 ms
[*] Recovered full observed sequence
[*] Computed answer: 728854848203968719
Flag: b'KCSC{local_flag}'

[*] Stopped process 'python3' (pid 18452)
"""
