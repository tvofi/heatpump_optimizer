"""KNOWN-OPEN game of coordinator_private_reach, by 57's edit on the functions 57 leaves alone: one that reads the
coordinator's privates becomes a static method bound back to its name. ``tests/structure.py``'s role engine does not
follow a call through that name, so the reads are no longer the coordinator's. The footprint still charges it (C27)."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "static", "reach"]
runpy.run_path(str(Path(__file__).with_name("57_footprint_static_wrap.py")), run_name="__main__")
