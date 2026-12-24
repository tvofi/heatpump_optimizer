"""KNOWN-OPEN game of dead_members, by 56's edit on the locals 56 leaves alone: a receiver labelled ``Any`` or ``object``
no longer says which class it is, so every member of the name read off it counts as used. The dead member stays dead.
``tests/structure.py`` reads an untyped receiver that way on purpose: guessing would call live members dead."""
import runpy, sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], "receivers"]
runpy.run_path(str(Path(__file__).with_name("56_dup_annotate_locals.py")), run_name="__main__")
