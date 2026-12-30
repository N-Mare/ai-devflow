#!/usr/bin/env python3
import sys
from pathlib import Path
import runpy

if __name__=="__main__":
    sys.dont_write_bytecode=True
    runpy.run_path(str(Path(__file__).resolve().parent/"skills/dev-flow/scripts/devflow.py"),run_name="__main__")
