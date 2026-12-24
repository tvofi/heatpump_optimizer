"""Variant of 56: the attribute and subscript targets of each copy are labelled too (``self.x: T = e``)."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "attributes"]
runpy.run_path(str(Path(__file__).with_name("56_dup_annotate_locals.py")), run_name="__main__")
