# Notation

This repository uses the following notation.

| Symbol | Meaning |
|---|---|
| $m$ | modulus |
| $n$ | Fibonacci LFSR order |
| $k$ | bit length, usually $k=\lceil\log_2 m\rceil$ |
| $h$ | number of public high bits |
| $\ell$ | number of hidden low bits |
| $a_i$ | full LFSR element |
| $y_i$ | public truncated high-bit output |
| $z_i$ | hidden low-bit part |
| $c_i$ | feedback coefficient |
| $N$ | number of observed truncated outputs |

The truncation model is

$$
a_i = 2^\ell y_i + z_i,\qquad 0 \le z_i < 2^\ell .
$$

The recurrence convention is

$$
a_{i+n}
\equiv c_0a_i + c_1a_{i+1} + \cdots + c_{n-1}a_{i+n-1}
\pmod m .
$$

The characteristic polynomial is therefore

$$
f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_1x-c_0 .
$$

The solver API expects feedback coefficients $c_0,\dots,c_{n-1}$, not the raw coefficients of $f(x)$.
