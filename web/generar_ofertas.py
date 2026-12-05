#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


def main():
    script = Path(__file__).resolve().parent / "generar_web.py"
    raise SystemExit(subprocess.call([sys.executable, str(script)]))


if __name__ == "__main__":
    main()
