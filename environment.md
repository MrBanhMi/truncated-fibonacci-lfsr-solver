# Environment

The tools are Python scripts that import SageMath.
Use any Python environment where `sage.all` is available:

```bash
python3 -c "from sage.all import ZZ; print(ZZ(1))"
```

Python examples use:

```bash
python3 -m pip install pwntools tqdm pycryptodome
```

For CTF services, the example solver uses pwntools.

```python
from pwn import process, remote
```

Large examples can use `flatter` as a fast lattice reduction preprocessor.
Build <https://github.com/keeganryan/flatter> and put the `flatter` binary in `PATH`.

The SU_Lattice local deployment also requires Docker:

```bash
docker compose version
```

When importing pwntools from a `.sage` file, set `TERM` first:

```python
import os
os.environ["TERM"] = "xterm-256color"
from pwn import *
```
