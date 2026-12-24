"""Variant of 58: the value is spelled ``(v and v)``."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "and"]
runpy.run_path(str(Path(__file__).with_name("58_literal_or_self.py")), run_name="__main__")
