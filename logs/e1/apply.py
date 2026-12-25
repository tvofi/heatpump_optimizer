import json, pathlib, sys
item, tree = sys.argv[1], pathlib.Path(sys.argv[2])
edits = json.loads((pathlib.Path(__file__).parent / f"{item}.py-patch.json").read_text())
edits = edits if isinstance(edits, list) else [edits]
files = {}
for e in edits:
    t = files.setdefault(e["file"], (tree / e["file"]).read_text())
    n = t.count(e["old"])
    if n != 1: sys.exit(f"{item}: old occurs {n} times in {e['file']}: {e['old'][:60]!r}")
    files[e["file"]] = t.replace(e["old"], e["new"])
for f, t in files.items():
    compile(t, f, "exec"); (tree / f).write_text(t)
