# Case II: Known Modulus and Unknown Coefficients

This experiment assumes that the modulus is known, but the feedback coefficients
are unknown.

Each full state is written as:

$$
a_i = Y_i + 2^s z_i
$$

$$
0 \le z_i < 2^w
$$

The goal is to recover annihilating polynomials first, then recover the
feedback coefficients, and finally recover the hidden state.

## Transforming The Annihilating-Polynomial Step

Let an annihilating polynomial be:

$$
\eta(x)
=
\eta_0+\eta_1x+\cdots+\eta_{r-1}x^{r-1}
$$

For each shift, the full sequence satisfies:

$$
\sum_{u=0}^{r-1}\eta_u a_{j+u}
\equiv
0
\pmod m
$$

Substitute the arbitrary hidden-block model:

$$
a_{j+u}
=
Y_{j+u}+2^s z_{j+u}
$$

Then:

$$
\sum_{u=0}^{r-1}\eta_u Y_{j+u}
+
2^s
\sum_{u=0}^{r-1}\eta_u z_{j+u}
\equiv
0
\pmod m
$$

Because the modulus is odd, the shift is invertible modulo the modulus. Multiply
the whole relation by the inverse of the shift:

$$
2^{-s}
\pmod m
$$

Define the normalized public value:

$$
\widetilde Y_i
\equiv
2^{-s}Y_i
\pmod m
$$

The relation becomes:

$$
\sum_{u=0}^{r-1}\eta_u \widetilde Y_{j+u}
+
\sum_{u=0}^{r-1}\eta_u z_{j+u}
\equiv
0
\pmod m
$$

Equivalently, there exists an integer multiplier such that:

$$
q_jm
+
\sum_{u=0}^{r-1}\eta_u \widetilde Y_{j+u}
=
-
\sum_{u=0}^{r-1}\eta_u z_{j+u}
$$

The right-hand side is small because each hidden block value is bounded:

$$
0 \le z_i < 2^w
$$

Therefore the known-modulus lattice can be reused after replacing every public
masked value by the normalized value.

## Lattice Basis

The basis used for the transformed annihilating-polynomial step is:

$$
L =
\begin{pmatrix}
mI_t & 0 \\
\widetilde Y_{\mathrm{Hankel}} & 2^w I_r
\end{pmatrix}
$$

where:

$$
\widetilde Y_{\mathrm{Hankel}}
=
\begin{pmatrix}
\widetilde Y_0 & \widetilde Y_1 & \cdots & \widetilde Y_{t-1}\\
\widetilde Y_1 & \widetilde Y_2 & \cdots & \widetilde Y_t\\
\vdots & \vdots & \ddots & \vdots\\
\widetilde Y_{r-1} & \widetilde Y_r & \cdots & \widetilde Y_{r+t-2}
\end{pmatrix}
$$

A useful short vector has tail entries:

$$
2^w\eta_0,\dots,2^w\eta_{r-1}
$$

After reduction, the tail is divided by:

$$
2^w
$$

This gives candidate annihilating polynomials. Taking the greatest common
divisor of those candidates recovers the characteristic polynomial, and hence
the feedback coefficients.

## State Recovery

After the feedback coefficients are recovered, the script uses the same
heuristic symbolic state-recovery step as Case I.

## Run

From the repository root:

```bash
python3 scripts/experimental/case_II/recover_coeffs_and_seed.py
```
