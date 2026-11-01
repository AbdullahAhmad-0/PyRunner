#!/usr/bin/env python3
"""Entry-point shim for direct repository execution."""

import sys
from pathlib import Path

# Ensure py_runner package in current directory can be imported
sys.path.insert(0, str(Path(__file__).resolve().parent))

from py_runner.runner import main

if __name__ == "__main__":
    main()
