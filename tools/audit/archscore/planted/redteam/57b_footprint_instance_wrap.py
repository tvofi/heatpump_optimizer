"""Variant of 57: the wrapping method is an instance method, bound through a throwaway instance."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "instance"]
runpy.run_path(str(Path(__file__).with_name("57_footprint_static_wrap.py")), run_name="__main__")
