#!/usr/bin/env python3
"""
Run a compact health check for the solver demos.

The smoke test imports the demo functions directly and runs all synthetic
cases. It is intentionally small: failures should mean that a public example,
import path, or core solver path is broken.
"""

import contextlib
import io
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from examples.demo.demo import demo1, demo2, demo3, demo4, demo5, demo6


DEMOS = [
    ("demo1", demo1),
    ("demo2", demo2),
    ("demo3", demo3),
    ("demo4", demo4),
    ("demo5", demo5),
    ("demo6", demo6),
]


def main():
    failures = []

    for name, fn in DEMOS:
        print(f"[*] running {name}")
        buffer = io.StringIO()
        try:
            with contextlib.redirect_stdout(buffer):
                fn()
        except Exception as exc:
            failures.append((name, exc, buffer.getvalue()))
            print(f"[!] {name} failed: {exc}")
        else:
            print(f"[+] {name} passed")

    if failures:
        print()
        print("[!] smoke test failures:")
        for name, exc, output in failures:
            print(f"--- {name}: {exc}")
            print(output[-4000:])
        return 1

    print()
    print("[+] all smoke tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
