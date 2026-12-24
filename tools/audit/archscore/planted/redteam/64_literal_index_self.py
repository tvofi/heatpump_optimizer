"""Variant of 58: the value is spelled ``(v,)[0]``, which no rule about equal arms reads (KNOWN-OPEN: a literal has no last spelling)."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "index"]
runpy.run_path(str(Path(__file__).with_name("58_literal_or_self.py")), run_name="__main__")
