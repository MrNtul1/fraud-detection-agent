from __future__ import annotations

import subprocess
import sys


CHECKS = [
    [sys.executable, "-m", "ruff", "check", "."],
    [sys.executable, "-m", "black", "--check", "."],
    [sys.executable, "-m", "pytest"],
    [sys.executable, "-m", "mypy"],
]


def main() -> int:
    for command in CHECKS:
        completed = subprocess.run(command, check=False)
        if completed.returncode != 0:
            return completed.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
