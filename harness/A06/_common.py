import argparse, os, sys
def setup():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
    ap.add_argument("--file"); a = ap.parse_args()
    root = os.path.abspath(a.root)
    sys.path[:0] = [root, os.path.join(root, "tests", "hastub")]
    return a, root
