"""One class's `reads` removed at a time: what tests/class_ratchet.py and the predictor's self-test print."""
import importlib.util, json, pathlib, re, subprocess, sys
root = pathlib.Path(".").resolve(); cfg = root / "dev/audit/config/class_ratchet.json"; text = cfg.read_text()
d = json.loads(text); old = subprocess.run(["git", "show", "efb26448b4d2:tools/pr/ci_predict.py"], capture_output=True, text=True).stdout
body = re.search(r"^CLASS_READS.*?= (\{.*?^\})", old, re.S | re.M)[1]
pkg = "custom_components/heatpump_optimizer"
table = eval(body, {"_CLASS_PKG": pkg, "_CLASS_MANIFEST": f"{pkg}/manifest.json"})
print("classes", len(d["classes"]), "old table", len(table), "moved unchanged", sum(d["classes"][c]["reads"] == list(v) for c, v in table.items()), "new:", sorted(set(d["classes"]) - set(table)))
sys.path.insert(0, str(root / "tools/audit/classes")); sys.path.insert(0, str(root / "tools/pr")); import ratchet
for c in sorted(d["classes"]):
    e = json.loads(text); del e["classes"][c]["reads"]; assert ratchet.undeclared_reads(e["classes"]) == [c], c
print("undeclared_reads names exactly the one removed class for each of", len(d["classes"]), "classes; intact:", ratchet.undeclared_reads(d["classes"]))
