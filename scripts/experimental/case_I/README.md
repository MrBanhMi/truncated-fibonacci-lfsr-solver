# Case I: Known Modulus and Known Coefficients

This experiment assumes that both the modulus and the feedback coefficients are
known.

The leakage model is:

$$
a_i = Y_i + 2^s z_i
$$

$$
0 \le z_i < 2^w
$$

The heuristic part is the state-recovery step. The first observed state is
written symbolically:

$$
a_i = Y_i + 2^s z_i
$$

Then the recurrence is evaluated symbolically. Future states become linear
polynomials in the hidden variables:

$$
z_0,z_1,\dots,z_{n-1}
$$

For each future public value, the script forms:

$$
2^{-s}(a_j - Y_j) \pmod m
$$

The target values remain small:

$$
0 \le z_j < 2^w
$$

After lattice reduction reveals the hidden block values, the script rebuilds
the observed full state and rewinds the recurrence to recover the initial seed.

## Run

From the repository root:

```bash
python3 scripts/experimental/case_I/recover_seed.py
```
