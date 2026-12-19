#!/usr/bin/env bash
# D5 c9: the RECORD_CLASS_RES comment in tools/release/stamp.py ("carries the same <N>
# regexes") against the executed tuple: len(stamp.RECORD_CLASS_RES) after import.
# Key: (a) the stated number word vs the tuple's length (the copy's own length is printed too);
# (b) the module docstring's closed list of record-class globs vs paths record_class_paths accepts.
# usage: bash stamp_c1.sh <tree root>   -> RESULT stamp_c1_contradicted=<n>
set -euo pipefail
R=${1:?tree root}
cd "$R"
PYTHONPATH=tests/hastub python3 - <<'PY'
import re, sys, importlib.util
spec = importlib.util.spec_from_file_location("stamp_c9", "tools/release/stamp.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src = open("tools/release/stamp.py", encoding="utf-8").read()
words = "zero one two three four five six seven eight nine ten".split()
said = re.search(r"carries the same (\w+) regexes", src).group(1)
said_n = words.index(said) if said in words else int(said)
n = len(m.RECORD_CLASS_RES)
js = open("tools/policy/policy_lint.mjs", encoding="utf-8").read()
blk = re.search(r"RECORD_CLASS_RES\s*=\s*\[\n(.*?)\n\]", js, re.S)
jn = len(re.findall(r"/\^", blk.group(1))) if blk else None
bad = int(said_n != n)
print(f"(a) comment says {said} ({said_n}); stamp.RECORD_CLASS_RES holds {n}; policy_lint.mjs copy holds {jn}: {'CONTRADICTED' if bad else 'ok'}")
# (b) the module docstring's closed list ("touched only the record's own files -- <globs>, and
# nothing else") against what record_class_paths accepts: one sample path per regex.
import fnmatch
doc = " ".join(m.__doc__.split())
lst = re.search(r"touched only the record's own files -- (.*?), and nothing else", doc).group(1)
globs = re.findall(r"`([^`]+)`", lst)
samples = [rx.pattern.strip("^$").replace("[^/]+", "x1").replace("\\", "") for rx in m.RECORD_CLASS_RES]
extra = [p for p in samples if m.record_class_paths([p]) and not any(fnmatch.fnmatch(p, g) for g in globs)]
print(f"(b) docstring lists {globs}; record_class_paths also accepts {extra}: {'CONTRADICTED' if extra else 'ok'}")
bad += int(bool(extra))
print(f"RESULT stamp_c1_contradicted={bad}")
PY
