"""Variant of 58: the value is spelled ``(v if True else v)``."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "ifexp"]
runpy.run_path(str(Path(__file__).with_name("58_literal_or_self.py")), run_name="__main__")
