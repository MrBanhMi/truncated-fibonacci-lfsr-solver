# Arbitrary Hidden Block Experiments

These scripts explore one contiguous hidden bit block at an arbitrary bit
offset. The public value is obtained by replacing the hidden block with zeros.

$$
a_i = Y_i + 2^s z_i
$$

$$
0 \le z_i < 2^w
$$

Here `s` is the hidden-block offset and `w` is the hidden-block width.

This directory is experimental. The code is kept separate from the stable
function-first solver API.

## Cases

| Folder | Assumption | Script | Scope |
|---|---|---|---|
| `case_I` | Modulus and feedback coefficients are known | `recover_seed.py` | Heuristic state recovery |
| `case_II` | Modulus is known, feedback coefficients are unknown | `recover_coeffs_and_seed.py` | Recover coefficients, then recover state |

## Run

From the repository root:

```bash
python3 scripts/experimental/case_I/recover_seed.py
python3 scripts/experimental/case_II/recover_coeffs_and_seed.py
```

## Notes

Case I uses the symbolic idea only at the state-recovery step.

Case II first transforms the public masked values during annihilating-polynomial
recovery. After the feedback coefficients are recovered, it reuses the same
symbolic state-recovery idea as Case I.

The unknown-modulus case is not implemented here. In that setting, the modular
inverse of the bit shift cannot be computed before the modulus is recovered.
