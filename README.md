# Truncated Fibonacci LFSR Attacks

This repository contains notes, tools, and examples for predicting truncated Fibonacci LFSRs over integer residue rings.

The implementation is an educational Sage/Python toolkit following the attack ideas and notation from two reference papers:

- Paper 1: [IACR ePrint 2025/2323](https://eprint.iacr.org/2025/2323)
- Paper 2: [IACR ePrint 2022/1134](https://eprint.iacr.org/2022/1134.pdf)

The code adapts the paper techniques into reusable CTF-style solver functions, demos, and a local challenge example.
It is not meant to be a line-by-line reproduction of either paper; some names and interfaces are adjusted for clarity and practical use.

The basic leakage model is

$$
a_i = 2^\ell y_i + z_i,\qquad 0 \le z_i < 2^\ell .
$$

Here `y_i` is the public high-bit output and `z_i` is the hidden low-bit part.

The attack pipeline is:

```text
truncated outputs
-> annihilating polynomials
-> recover modulus
-> recover feedback coefficients
-> recover hidden low bits
-> recover the initial state
```

## Repository Layout

```text
docs/
  report_vi.md                      Vietnamese report
  notation.md                       Quick notation reference

scripts/
  lsb_truncated_fibonacci_lfsr_solver.py
                                    Stable function-first facade API
  solver/
    reduction.py                    LLL, BKZ, flatter, and BKZ timeout handling
    lattices.py                     Known/unknown-modulus lattice construction
    polynomials.py                  Annihilating polynomials, lifting, and CRT
    modulus.py                      Resultant-based modulus recovery
    state.py                        Kannan embedding, low bits, and rewind
    params.py                       Heuristics, validation, and case parameters
    utils.py                        Parsing, factorization, and small helpers
  experimental/
    README.md                       Overview of arbitrary hidden-block experiments
    case_I/
      README.md
      recover_seed.py               Case I: heuristic state recovery
    case_II/
      README.md
      recover_coeffs_and_seed.py    Case II: recover coefficients and seed

examples/
  demo/
    demo.py                          Synthetic demos for all supported cases

  ctf_challenge/
    KCSC_PRNG/
      chall/                         Local Python challenge
      solve/                         End-to-end solver
    SU_Lattice/
      chall/                         Source-based local deployment
      solve/                         End-to-end solver
```

For the full derivation and notation, start from `docs/report_vi.md`.

## Solver Cases

The API can either solve a specific case or choose the case automatically from the provided parameters.

| Given parameters | Case | Goal |
|---|---|---|
| Modulus `m` and feedback coefficients | Case I | Recover the full observed sequence and initial state |
| Modulus `m` only | Case II | Recover feedback coefficients, then recover state |
| feedback coefficients only | Known-coefficient Case III | Recover modulus, then recover state |
| Neither modulus `m` nor coefficients | Case III | Recover modulus, feedback coefficients, and state |

Odd composite moduli are supported in Case I and Case II when the factorization is provided with `factors`.
Case II recovers the characteristic polynomial modulo each prime power and combines the result with CRT.
The solver does not factor `m` automatically; if `m` is composite, pass its prime-power factorization explicitly.
Case III currently supports prime modulus candidates only.

## Experimental Work

The folder `scripts/experimental/` contains experimental code for one
contiguous hidden bit block at an arbitrary offset:

$$
a_i = Y_i + 2^s z_i
$$

$$
0\le z_i<2^w
$$

Run the synthetic demos from the repository root:

```bash
python3 scripts/experimental/case_I/recover_seed.py
python3 scripts/experimental/case_II/recover_coeffs_and_seed.py
```

Case I assumes that the modulus and feedback coefficients are known. The
heuristic part is the state-recovery step.

Case II assumes that the modulus is known, but the feedback coefficients are
unknown. It first transforms the public masked values during
annihilating-polynomial recovery, then recovers the observed state.

These scripts are not part of the core paper-style solver yet.

## TODO / Future Work

- Extend the arbitrary hidden-block experiment to multiple hidden blocks per output.
- Harden the arbitrary hidden-block Case II experiment and integrate it into the function-first facade API.
- Revisit Case III when the missing bits are not low-order bits, where the modulus is unknown and the modular inverse of the bit shift cannot be computed in advance.

## Quick Start

Use a Python environment where SageMath is available:

```bash
python3 -c "from sage.all import ZZ; print(ZZ(1))"
```

For dependency notes, see `environment.md`.

If you only want to see the solver workflow first, run the built-in demos:

```bash
python3 examples/demo/demo.py
python3 examples/demo/demo.py 1
python3 examples/demo/demo.py 2
python3 examples/demo/demo.py 3
python3 examples/demo/demo.py 4
python3 examples/demo/demo.py 5
python3 examples/demo/demo.py 6
python3 examples/demo/demo.py composite
```

For a compact health check, run:

```bash
python3 scripts/run_smoke_tests.py
```

The demos use a small `FibonacciLFSR` challenge generator instead of fixed hard-coded instances.
Each run generates synthetic high-bit outputs, hides the relevant parameters for the selected case, then recovers the hidden state and any missing parameters.
The generator samples feedback coefficients and interprets them through

$$
f(x) = x^n - \sum_{i=0}^{n-1} c_i x^i .
$$

By default, demo instances require this characteristic polynomial to be irreducible over `GF(m)` when `m` is prime.
For composite-modulus demos, the check is performed modulo each prime factor of `m`.
`demo4` and `demo5` show Case I and Case II over an odd composite modulus.
`demo6` shows the simpler Case III variant where the feedback coefficients are known but the modulus is hidden.

To change demo parameters, edit the constants near the top of `examples/demo/demo.py`.

You can also import the demos as ordinary Python functions:

```python
from examples.demo.demo import FibonacciLFSR, demo2

demo2()

lfsr = FibonacciLFSR.random_prime(n=4, k=21, ell=8, seed=2026)
ys = lfsr.outputs(80)
```

For the included Python CTF example:

```bash
cd examples/ctf_challenge/KCSC_PRNG/solve
python3 solve.py
```

The local flag for this challenge is stored in `examples/ctf_challenge/KCSC_PRNG/chall/secret.py`.

For the SU CTF 2026 `SU_Lattice` exercise:

```bash
cd "examples/ctf_challenge/SU_Lattice/chall"
sage main.sage
docker compose up --build

# in another terminal
cd "examples/ctf_challenge/SU_Lattice/solve"
python3 solve.py
```

## Function API

The solver is designed to be imported from CTF scripts. Import the functions you need:

```python
from scripts.lsb_truncated_fibonacci_lfsr_solver import (
    estimate_lattice_parameters,
    solve_case_i_from_outputs,
    solve_case_ii_from_outputs,
    solve_case_iii_from_outputs,
    solve_known_coeffs_unknown_modulus_from_outputs,
    solve_auto_from_outputs,
    feedback_coeffs_to_characteristic_coeffs,
    generate_sequence,
    truncate_high_bits,
)
```

The coefficients are feedback coefficients in the recurrence

$$
a_{i+n}
\equiv c_0 a_i + c_1 a_{i+1} + \cdots + c_{n-1} a_{i+n-1}
\pmod m .
$$

They are not the raw coefficients of the characteristic polynomial.

In the tables below, `int` can be a Python `int` or a Sage `Integer`.
The type `list[int]` means a Python list whose entries are integers.
The type `str` means a Python string.

### Common Parameters

| Parameter | Type | Meaning |
|---|---|---|
| `n` | `int` | LFSR order. |
| `k` | `int` | Bit length of the modulus, equal to `ceil(log2(m))`. |
| `h` | `int` | Number of public high bits in each output. |
| `ell` | `int` | Number of hidden low bits. The solver assumes `h + ell = k`. |
| `outputs` | `list[int]` | List of public truncated values `y_i`. |
| `start_index` | `int` | Index of `outputs[0]` in the original full sequence. Use `start_index=n` when the first hint is `a_n`, as in many `next()`-style PRNG challenges. |
| `d` | `int` | Number of truncated outputs used for the low-bit recovery lattice after `m` and the feedback coefficients are known. It must be larger than `n`. Larger values add constraints but make this lattice slower. |
| `verbose` | `bool` | If `False`, suppresses the internal progress logs. |

### Lattice Parameters

| Parameter | Type | Meaning |
|---|---|---|
| `r`, `t` | `int` or `None` | Dimensions used in the annihilating-polynomial lattice. Case II and Case III need at least `r + t - 1` truncated outputs. |
| `margin` | `int` | Extra amount added to the Gaussian-heuristic base when `r` and `t` are omitted. The default is `0`; try `8`, `16`, or `32` if the first attempt is too tight. |
| `reduction` | `str` | Basis reduction pipeline: `"lll"`, `"bkz"`, `"lll+bkz"`, `"flatter"`, `"flatter+flatter"`, `"flatter+lll"`, or `"flatter+bkz"`. |
| `bkz_block` | `int` | BKZ block size used when `reduction` contains `"bkz"`. |
| `bkz_timeout` | `float`, `int`, or `None` | Timeout in seconds for each BKZ call. If set, BKZ runs in an isolated subprocess, so fplll crashes or hangs can be killed safely. Use `None` or `0` to run BKZ directly. |
| `poly_rows` | `int` | Number of reduced-basis rows inspected as candidate annihilating polynomials. |
| `max_resultants` | `int` | Maximum number of resultants used when searching for an unknown modulus. |

If `r` and `t` are omitted, the API computes a Gaussian-heuristic base and reports the minimum number of required outputs:

$$
\text{needed outputs}=r+t-1.
$$

For large matrices, `reduction="flatter"` is often much faster than BKZ.
It requires the external `flatter` binary to be installed and available in `PATH`.
If `flatter` is not installed, use `reduction="lll"` for SageMath LLL.
The old shorthand `bkz_block=0` still means LLL, and string values such as `bkz_block="flatter"` are accepted for backward compatibility, but new code should prefer `reduction`.

### Reduction Strategy

On large challenge lattices, running BKZ directly from the raw basis can be much slower than reducing the basis first.
A very effective practical strategy is:

```python
reduction="flatter+bkz"
bkz_block=20
```

This first uses `flatter` as a fast preprocessing step, then runs BKZ on a cleaner basis.
In local tests on the included CTF-style attack with `n=32`, `k=60`, `h=40`, `ell=20`, and a `256`-dimensional unknown-modulus lattice, this strategy recovered the flag in about 90 seconds on the test machine, while direct BKZ was much slower.
For large CTF instances, try the reduction modes in this order:

1. `reduction="flatter"`
2. `reduction="flatter+flatter"`
3. `reduction="flatter+lll"`
4. `reduction="flatter+bkz", bkz_block=20`
5. `reduction="lll+bkz", bkz_block=20`
6. `reduction="bkz", bkz_block=20`

If `flatter+bkz` works, it is usually the best balance between speed and reduction quality for this attack.
`flatter+flatter` is experimental: it can be worth trying because flatter is fast, but the second pass often gives little improvement if the first pass already stabilized the basis.

SageMath BKZ sometimes gets stuck inside fplll, for example with errors such as `infinite loop in babai`.
When using any reduction mode that contains `"bkz"`, set a timeout:

```python
reduction="flatter+bkz"
bkz_block=20
bkz_timeout=600
```

With `bkz_timeout` enabled, BKZ runs in a child process.
If the child process hangs, aborts, or exceeds the timeout, the parent solver remains alive and falls back instead of leaving the terminal stuck.

### Modulus Parameters

| Parameter | Type | Meaning |
|---|---|---|
| `modulus` | `int` or `None` | Known modulus `m`. |
| `factors` | `list[tuple[int, int]]`, `str`, or `None` | Explicit odd prime-power factorization of `m`, written as `[(p, e), ...]`. Required when `m` is composite because the solver does not factor `m` automatically. |
| `near_power` | `int` or `None` | The exponent `K` when an unknown prime modulus is known to be near `2^K`. |
| `near_side` | `"below"`, `"above"`, or `"around"` | `"below"` for `2^K - 2^s < m < 2^K`, `"above"` for `2^K < m < 2^K + 2^s`, or `"around"` for `2^K - 2^s < m < 2^K + 2^s`. |
| `modulus_offset_bits` | `int` or `None` | The offset exponent `s` in the near-power interval. If omitted, it defaults to `ell`. |

### Result Dictionary

The functions return a dictionary. The most useful keys are:

| Key | Type | Meaning |
|---|---|---|
| `case` | `str` | Selected attack case. |
| `modulus` | `int` | Recovered or provided modulus `m`. |
| `feedback_coefficients` | `list[int]` | Feedback coefficients `c_0, ..., c_{n-1}`. |
| `characteristic_coefficients` | `list[int]` | Characteristic polynomial coefficients in the order `[x^0, x^1, ..., x^n]`. |
| `initial_state` | `list[int]` | Recovered initial state. |
| `initial_state_sum_mod_m` | `int` | Sum of the recovered initial state modulo `m`, useful for the included CTF challenge. |
| `full_observed_sequence` | `list[int]` | First `d` recovered full values corresponding to the observed truncated outputs. |
| `lattice_parameters` | `dict` | Selected `r`, `t`, heuristic base, and required output count. |

### `estimate_lattice_parameters`

Use this helper before collecting hints. It tells you which `r` and `t` will be used, and therefore how many outputs you should collect.

| Parameter | Type | Required? | Meaning |
|---|---|---|---|
| `n` | `int` | Yes | LFSR order. |
| `k` | `int` | Yes | Bit length of the modulus. |
| `h` | `int` | Yes | Number of public high bits. |
| `r`, `t` | `int` or `None` | No | Manually selected lattice dimensions. If one is omitted, the other value is reused. |
| `margin` | `int` | No | Extra amount added to the Gaussian-heuristic base when `r` and `t` are omitted. |
| `verbose` | `bool` | No | Prints the selected parameters and the required output count. |

Example:

```python
params = estimate_lattice_parameters(
    n=24,
    k=60,
    h=40,
    margin=16,
    verbose=True,
)

r = params["r"]
t = params["t"]
needed = params["needed"]
```

### `solve_case_i_from_outputs`

Use this when both `m` and the feedback coefficients are known.

| Parameter | Type | Required? | Meaning |
|---|---|---|---|
| `n`, `k`, `h`, `ell` | `int` | Yes | Core public leakage parameters. |
| `outputs` | `list[int]` | Yes | Public truncated values `y_i`. |
| `modulus` | `int` or `None` | Yes, unless `factors` is enough | Known modulus `m`. |
| `coeffs` | `list[int]` | Yes | Known feedback coefficients. |
| `factors` | `list[tuple[int, int]]`, `str`, or `None` | No | Prime-power factorization of `m` when `m` is odd composite. |
| `start_index` | `int` | No | Original sequence index of `outputs[0]`. |
| `d` | `int` | No | Number of outputs used in the low-bit recovery lattice. |
| `reduction` | `str` | No | Reduction method for low-bit recovery. Use `"lll"`, `"bkz"`, `"lll+bkz"`, `"flatter"`, `"flatter+flatter"`, `"flatter+lll"`, or `"flatter+bkz"`. |
| `bkz_block` | `int` | No | BKZ block size when `reduction` contains `"bkz"`. |
| `bkz_timeout` | `float`, `int`, or `None` | No | Timeout in seconds for each isolated BKZ call. |
| `verbose` | `bool` | No | Controls progress logs. |

Example:

```python
result = solve_case_i_from_outputs(
    n=24,
    k=60,
    h=40,
    ell=20,
    outputs=ys,
    modulus=m,
    coeffs=coeffs,
    start_index=24,
    d=64,
    reduction="bkz",
    bkz_block=20,
    bkz_timeout=600,
    verbose=True,
)

print(result["initial_state"])
print(result["initial_state_sum_mod_m"])
```

### `solve_case_ii_from_outputs`

Use this when `m` is known but the feedback coefficients are unknown.

| Parameter | Type | Required? | Meaning |
|---|---|---|---|
| `n`, `k`, `h`, `ell` | `int` | Yes | Core public leakage parameters. |
| `outputs` | `list[int]` | Yes | Public truncated values `y_i`. |
| `modulus` | `int` or `None` | Yes, unless `factors` is enough | Known modulus `m`. |
| `factors` | `list[tuple[int, int]]`, `str`, or `None` | No | Required when `m` is odd composite. |
| `r`, `t` | `int` or `None` | No | Dimensions for finding annihilating polynomials. |
| `margin` | `int` | No | Extra safety added when `r` and `t` are omitted. |
| `d` | `int` | No | Number of outputs used after the feedback coefficients are recovered. |
| `reduction` | `str` | No | Reduction method for lattice reductions. Use `"lll"`, `"bkz"`, `"lll+bkz"`, `"flatter"`, `"flatter+flatter"`, `"flatter+lll"`, or `"flatter+bkz"`. |
| `bkz_block` | `int` | No | BKZ block size when `reduction` contains `"bkz"`. |
| `bkz_timeout` | `float`, `int`, or `None` | No | Timeout in seconds for each isolated BKZ call. |
| `poly_rows` | `int` | No | Number of reduced rows inspected as candidate annihilating polynomials. |
| `start_index` | `int` | No | Original sequence index of `outputs[0]`. |
| `verbose` | `bool` | No | Controls progress logs. |

Example:

```python
result = solve_case_ii_from_outputs(
    n=24,
    k=60,
    h=40,
    ell=20,
    outputs=ys,
    modulus=m,
    r=88,
    t=88,
    margin=16,
    start_index=24,
    d=64,
    reduction="flatter",
    bkz_block=20,
    bkz_timeout=600,
    poly_rows=32,
    verbose=True,
)

print(result["feedback_coefficients"])
print(result["initial_state"])
print(result["initial_state_sum_mod_m"])
```

With an odd composite modulus, pass the factorization explicitly:

Example:

```python
result = solve_case_ii_from_outputs(
    n=4,
    k=21,
    h=13,
    ell=8,
    outputs=ys,
    modulus=1050703,
    factors=[(101, 2), (103, 1)],
    r=29,
    t=29,
    d=20,
    reduction="bkz",
    bkz_block=10,
    bkz_timeout=600,
    poly_rows=24,
)
```

### `solve_known_coeffs_unknown_modulus_from_outputs`

Use this when the feedback coefficients are known but the prime modulus is unknown.

| Parameter | Type | Required? | Meaning |
|---|---|---|---|
| `n`, `k`, `h`, `ell` | `int` | Yes | Core public leakage parameters. |
| `outputs` | `list[int]` | Yes | Public truncated values `y_i`. |
| `coeffs` | `list[int]` | Yes | Known feedback coefficients. |
| `near_power` | `int` | Yes | Exponent `K` for the near-power search around `2^K`. |
| `near_side` | `"below"`, `"above"`, or `"around"` | No | Chooses whether `m` is below, above, or on either side of `2^K`. |
| `modulus_offset_bits` | `int` or `None` | No | Search offset exponent `s`; defaults to `ell`. |
| `r`, `t` | `int` or `None` | No | Dimensions for collecting candidate relations. |
| `margin` | `int` | No | Extra safety added when `r` and `t` are omitted. |
| `start_index` | `int` | No | Original sequence index of `outputs[0]`. |
| `d` | `int` | No | Number of outputs used after `m` is recovered. |
| `reduction` | `str` | No | Reduction method for lattice reductions. Use `"lll"`, `"bkz"`, `"lll+bkz"`, `"flatter"`, `"flatter+flatter"`, `"flatter+lll"`, or `"flatter+bkz"`. |
| `bkz_block` | `int` | No | BKZ block size when `reduction` contains `"bkz"`. |
| `bkz_timeout` | `float`, `int`, or `None` | No | Timeout in seconds for each isolated BKZ call. |
| `poly_rows` | `int` | No | Number of reduced rows inspected as candidate relations. |
| `max_resultants` | `int` | No | Maximum number of resultants used to search for `m`. |
| `verbose` | `bool` | No | Controls progress logs. |

Example:

```python
result = solve_known_coeffs_unknown_modulus_from_outputs(
    n=24,
    k=60,
    h=40,
    ell=20,
    outputs=ys,
    coeffs=coeffs,
    near_power=60,
    near_side="below",
    modulus_offset_bits=20,
    start_index=24,
    r=88,
    t=88,
    margin=16,
    d=64,
    reduction="bkz",
    bkz_block=20,
    bkz_timeout=600,
    poly_rows=32,
    max_resultants=12,
    verbose=True,
)

print(result["modulus"])
print(result["initial_state"])
```

### `solve_case_iii_from_outputs`

Use this when both the prime modulus and the feedback coefficients are unknown.

| Parameter | Type | Required? | Meaning |
|---|---|---|---|
| `n`, `k`, `h`, `ell` | `int` | Yes | Core public leakage parameters. |
| `outputs` | `list[int]` | Yes | Public truncated values `y_i`. |
| `near_power` | `int` | Yes | Exponent `K` for the near-power search around `2^K`. |
| `near_side` | `"below"`, `"above"`, or `"around"` | No | Chooses whether `m` is below, above, or on either side of `2^K`. |
| `modulus_offset_bits` | `int` or `None` | No | Search offset exponent `s`; defaults to `ell`. |
| `r`, `t` | `int` or `None` | No | Dimensions for finding annihilating polynomials. |
| `margin` | `int` | No | Extra safety added when `r` and `t` are omitted. |
| `start_index` | `int` | No | Original sequence index of `outputs[0]`. |
| `d` | `int` | No | Number of outputs used after `m` and the coefficients are recovered. |
| `reduction` | `str` | No | Reduction method for lattice reductions. Use `"lll"`, `"bkz"`, `"lll+bkz"`, `"flatter"`, `"flatter+flatter"`, `"flatter+lll"`, or `"flatter+bkz"`. |
| `bkz_block` | `int` | No | BKZ block size when `reduction` contains `"bkz"`. |
| `bkz_timeout` | `float`, `int`, or `None` | No | Timeout in seconds for each isolated BKZ call. |
| `poly_rows` | `int` | No | Number of reduced rows inspected as candidate annihilating polynomials. |
| `max_resultants` | `int` | No | Maximum number of resultants used to search for `m`. |
| `verbose` | `bool` | No | Controls progress logs. |

Example:

```python
result = solve_case_iii_from_outputs(
    n=24,
    k=60,
    h=40,
    ell=20,
    outputs=ys,
    near_power=60,
    near_side="below",
    modulus_offset_bits=20,
    start_index=24,
    r=88,
    t=88,
    margin=16,
    d=64,
    reduction="flatter+bkz",
    bkz_block=20,
    bkz_timeout=600,
    poly_rows=32,
    max_resultants=12,
    verbose=True,
)

print(result["modulus"])
print(result["feedback_coefficients"])
print(result["initial_state_sum_mod_m"])
```

### `solve_auto_from_outputs`

Use `solve_auto_from_outputs` if you are not sure which case-specific function to call. The function selects the case from the arguments you provide.

| Parameter | Type | Required? | Meaning |
|---|---|---|---|
| `n`, `k`, `h`, `ell` | `int` | Yes | Core public leakage parameters. |
| `outputs` | `list[int]` | Yes | Public truncated values `y_i`. |
| `modulus` | `int` or `None` | No | If provided, the solver chooses Case I or Case II. |
| `factors` | `list[tuple[int, int]]`, `str`, or `None` | No | Factorization for odd composite Case I or Case II. |
| `coeffs` | `list[int]` or `None` | No | If provided with `modulus`, selects Case I; if provided without `modulus`, selects known-coefficient Case III. |
| `near_power` | `int` or `None` | Required when `modulus` is unknown | Exponent `K` for the near-power search around `2^K`. |
| `near_side` | `"below"`, `"above"`, or `"around"` | No | Chooses whether `m` is below, above, or on either side of `2^K`. |
| `modulus_offset_bits` | `int` or `None` | No | Search offset exponent `s`; defaults to `ell`. |
| `r`, `t` | `int` or `None` | No | Controls the annihilating-polynomial lattice dimensions. |
| `margin` | `int` | No | Extra safety added when `r` and `t` are omitted. |
| `start_index`, `d` | `int` | No | Controls low-bit recovery and rewinding. |
| `reduction` | `str` | No | Basis reduction pipeline: `"lll"`, `"bkz"`, `"lll+bkz"`, `"flatter"`, `"flatter+flatter"`, `"flatter+lll"`, or `"flatter+bkz"`. |
| `bkz_block` | `int` | No | BKZ block size when `reduction` contains `"bkz"`. |
| `bkz_timeout` | `float`, `int`, or `None` | No | Timeout in seconds for each isolated BKZ call. |
| `poly_rows`, `max_resultants` | `int` | No | Controls candidate polynomial selection and modulus recovery. |
| `verbose` | `bool` | No | Controls progress logs. |

Example:

```python
result = solve_auto_from_outputs(
    n=24,
    k=60,
    h=40,
    ell=20,
    outputs=ys,
    # Provide any known values. For example:
    modulus=m,          # omit if m is unknown
    coeffs=None,        # pass coeffs if known
    factors=None,       # pass [(p, e), ...] if m is odd composite
    near_power=60,
    near_side="below",
    modulus_offset_bits=20,
    start_index=24,
    r=88,
    t=88,
    margin=16,
    d=64,
    reduction="flatter",
    bkz_block=20,
    bkz_timeout=600,
    poly_rows=32,
    max_resultants=12,
    verbose=True,
)

print(result["case"])
print(result["modulus"])
print(result["initial_state_sum_mod_m"])
```

### Helper Functions

`generate_sequence` and `truncate_high_bits` are useful for tests, demos, and challenge generation.
`feedback_coeffs_to_characteristic_coeffs` converts recurrence coefficients into characteristic-polynomial coefficients.

Example:

```python
full = generate_sequence(
    initial_state=[123456, 234567, 345678, 456789],
    coeffs=[17, 12345, 54321, 999],
    modulus=1048583,
    count=80,
)

ys = truncate_high_bits(full, ell=8)
char_coeffs = feedback_coeffs_to_characteristic_coeffs([17, 12345, 54321, 999], 1048583)
```
