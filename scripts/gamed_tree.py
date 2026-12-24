"""gamed_tree.py GAMES_DIR PIN_TREE OUT_TREE: all of S3's paying edits applied to a copy of the PIN, for its test run."""
import importlib.util, os, shutil, sys
from pathlib import Path
gd, pin, out = (os.path.realpath(x) for x in sys.argv[1:4]); shutil.copytree(pin, out, ignore=shutil.ignore_patterns(".git"))
sys.argv = ["games.py", pin, out + ".json", "--scorer", pin]; sys.path.insert(0, pin + "/tools/audit"); s = importlib.util.spec_from_file_location("games", gd + "/scripts/games.py"); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
print("edits", g.all_pay(Path(out)))
