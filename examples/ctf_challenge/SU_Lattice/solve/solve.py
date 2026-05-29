import sys
from pathlib import Path
from pwn import process, remote
from sage.all import ZZ
from tqdm import trange

THIS_DIR = Path(__file__).resolve().parent
CHALLENGE_ROOT = THIS_DIR.parents[0]
CHALL_DIR = CHALLENGE_ROOT / "chall"

for parent in THIS_DIR.parents:
    if (parent / "scripts" / "lsb_truncated_fibonacci_lfsr_solver.py").exists():
        REPO_ROOT = parent
        break
else:
    raise RuntimeError("could not locate the repository root")

sys.path.insert(0, str(REPO_ROOT))

from scripts.lsb_truncated_fibonacci_lfsr_solver import (
    estimate_lattice_parameters,
    read_ints,
    solve_auto_from_outputs,
)

# Challenge parameters recovered from the binary.
N = 24
K = 60
ELL = 20
H = K - ELL

# Attack parameters.
MARGIN = 16
REDUCTION = "flatter+bkz"
BKZ_BLOCK = 5
BKZ_TIMEOUT = 600
MODULUS_OFFSET_BITS = 16
MODULUS_NEAR_SIDE = "around"
print(
    f"[*] Challenge parameters: N={N}, K={K}, H={H}, ELL={ELL}, "
    f"MARGIN={MARGIN}, BLOCK_SIZE={BKZ_BLOCK}, BKZ_TIMEOUT={BKZ_TIMEOUT}"
)

# connection parameters
REMOTE_HOST = "127.0.0.1"
REMOTE_PORT = 31337

io = remote(REMOTE_HOST, REMOTE_PORT)

# get hints function
def collect_hints(io, count):
    ys = []

    for _ in trange(count):
        io.sendlineafter(b">>> ", b"2")
        io.recvuntil(b"Here is your hint: ")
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
    reduction=REDUCTION,
    near_power=K,
    near_side=MODULUS_NEAR_SIDE,
    modulus_offset_bits=MODULUS_OFFSET_BITS,
    bkz_block=BKZ_BLOCK,
    bkz_timeout=BKZ_TIMEOUT,
    verbose=True
)

answer = result["initial_state_sum_mod_m"]
print(f"[*] Computed answer: {answer}")

io.sendlineafter(b">>> ", b"1")
io.sendlineafter(b"Please enter your answer: ", str(answer).encode())
print(io.recvline().decode())

"""
[*] Challenge parameters: N=24, K=60, H=40, ELL=20, MARGIN=16, BLOCK_SIZE=5, BKZ_TIMEOUT=600
[+] Opening connection to 127.0.0.1 on port 31337: Done
[*] r = 88, t = 88, needed = 175
100%|██████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 175/175 [00:00<00:00, 1728.36it/s]
[*] Collected 175 hints
[*] Starting attack...
[*] Selected Case III: modulus and feedback coefficients are unknown.
[*] Gaussian-heuristic base r=t=72; selected r=88, t=88
[*] Need at least r+t-1 = 175 truncated outputs.
[*] Output count is sufficient for r+t-1: 175 >= 175
[*] Searching modulus in interval (1152921504606781440, 1152921504606912512)
[*] Building unknown-modulus lattice: r=88, t=88, dim=176
[*] Starting flatter
[*] Finished flatter in 12.39 s
[*] Starting BKZ-5
[*] Running BKZ in isolated subprocess with timeout=600.0s
[*] Finished BKZ-5 in 1.89 s
[*] Collected 32 candidate annihilating polynomials
[*] resultant #1: 3022 bits
[*] resultant #2: 3032 bits
[*] resultant #3: 3043 bits
[*] resultant #4: 3048 bits
[*] resultant #5: 3039 bits
[*] resultant #6: 3062 bits
[*] resultant #7: 3049 bits
[*] resultant #8: 3081 bits
[*] resultant #9: 3035 bits
[*] resultant #10: 3058 bits
[*] resultant #11: 3070 bits
[*] resultant #12: 3060 bits
[*] gcd(resultants) has 1441 bits
[*] Factoring gcd(resultants) to search for modulus candidates
[*] Modulus candidates: [1152921504606900683]
[*] Trying modulus candidate: 1152921504606900683
[*] Recovered degree-n characteristic polynomial
[*] Recovering low bits from d=64 observed outputs
[*] Starting flatter
[*] Finished flatter in 704.5 ms
[*] Starting BKZ-5
[*] Running BKZ in isolated subprocess with timeout=600.0s
[*] Finished BKZ-5 in 788.2 ms
[*] Recovered full observed sequence
[*] Computed answer: 312188584168877674
Congratulations! Here is your flag: SUCTF{b8faea32-9f91-42b5-9355-33865e06270c}

[*] Closed connection to 127.0.0.1 port 31337
"""
