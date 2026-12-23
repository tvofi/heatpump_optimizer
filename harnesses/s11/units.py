"""Map every false/stale ledger row of D6-s11 to its sentence text and translation key(s). Run from the tree root."""
import json, sys, collections
sys.path.insert(0, "tools/audit")
import text_ledger as T
D = "dev/audit/rounds/round12/D6/s11/"
def load(root="."):
    files = open(D + "files.txt").read().split()
    units = T.enumerate_units(root, files, "D6")
    return units
def keys_of(obj, p=""):
    if isinstance(obj, dict):
        for k, v in obj.items(): yield from keys_of(v, p + "." + k if p else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj): yield from keys_of(v, f"{p}.{i}")
    elif isinstance(obj, str): yield p, obj
