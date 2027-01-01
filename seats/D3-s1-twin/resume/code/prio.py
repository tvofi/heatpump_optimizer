"""Writes work/prio.json: the sites that can tell most (no ledger entry, or a line changed since v11.0.0)."""
import json, re, subprocess

W = "@ROOT@/work/"
S = json.load(open(W + "sites.json"))
diff = subprocess.run(["git", "-C", "@ROOT@/repo", "diff", "-U0", "v11.0.0",
                       "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "--", "custom_components"],
                      capture_output=True, text=True, check=True).stdout
changed, f = set(), None
for line in diff.splitlines():
    if line.startswith("+++ "):
        f = line[6:]
    m = re.match(r"@@ .* \+(\d+)(?:,(\d+))? @@", line)
    if m:
        a, n = int(m.group(1)), int(m.group(2) or 1)
        changed |= {(f, i) for i in range(a, a + n)}
new = [s for s in S if (s["file"], s["line"]) in changed]
bare = [s for s in S if not s["kb"]]
a = {s["id"] for s in new} | {s["id"] for s in bare}
json.dump(sorted(a), open(W + "prio.json", "w"))
print("changed since v11.0.0", len(new), "no ledger entry", len(bare), "first group", len(a), "of", len(S))
