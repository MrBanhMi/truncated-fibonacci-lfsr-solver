# Demo

## Cases

| Demo | Case | Known Parameters | `solve_auto_from_outputs` Params |
|---|---|---|---|
| `1` | Case I | `m`, coefficients | `modulus=m, coeffs=coeffs` |
| `2` | Case II | `m` | `modulus=m` |
| `3` | Case III | none | `near_power=K, near_side=..., modulus_offset_bits=s` |
| `4` | Case I, composite `m` | `m`, factorization, coefficients | `modulus=m, factors=factors, coeffs=coeffs` |
| `5` | Case II, composite `m` | `m`, factorization | `modulus=m, factors=factors` |
| `6` | Known-coefficients Case III | coefficients | `coeffs=coeffs, near_power=K, near_side=..., modulus_offset_bits=s` |

## Setup

```bash
cd examples/demo
```

## Run

```bash
python3 demo.py
python3 demo.py 1
python3 demo.py 2
python3 demo.py 3
python3 demo.py 4
python3 demo.py 5
python3 demo.py 6
python3 demo.py composite
```

## Help

```bash
python3 demo.py help
```
