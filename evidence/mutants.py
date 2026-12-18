import subprocess, sys
from pathlib import Path
F = Path("tools/coverage/coverage_tree.sh"); orig = F.read_text()
M = {
 "M1 plain nproc": ("env -u OMP_NUM_THREADS -u OMP_THREAD_LIMIT nproc", "nproc"),
 "M2 sort by plan position only": ("sort -t$'\\t' -k1,1n -k2,2n", "sort -t$'\\t' -k2,2n"),
 "M3 no plan_view+doc_claims unit": ('k = ($2 == "plan_view" || $2 == "doc_claims") ? "plan_view+doc_claims" : $2', 'k = $2'),
 "M4 delete walls.tsv writer": ('"$OUT/scripts.tsv" > "$OUT/per/walls.tsv"', '"$OUT/scripts.tsv" > /dev/null'),
 "M5 drop reused walls carry": ('$2 == "reused" { if ($1 in b) print $1 "\\t" b[$1]; next }', '$2 == "reused" { next }'),
 "M6 non-atomic claim (cp)": ('mv "$f" "$q.taken/" 2> /dev/null || continue', 'cp "$f" "$q.taken/" 2> /dev/null || continue'),
 "M7 untimed before timed": ('(wt[k] < 0 ? 1 : -wt[k])', '(wt[k] < 0 ? -99999 : -wt[k])'),
 "M8 serial when lanes>1 ignored queue (lanes forced 1)": ('if [ "$lanes" -eq 1 ]; then', 'if true; then'),
 "M9 lane failure ignored": ('measure "$(cat "$q.taken/${f##*/}")" || return 1', 'measure "$(cat "$q.taken/${f##*/}")" || true'),
 "M10 wait rc ignored": ('[ "$rc" -eq 0 ] || exit 1\n}', 'true\n}'),
}
for name, (a, b) in [i for i in M.items() if i[0].split()[0] in sys.argv[2:]]:
    n = orig.count(a)
    if n != 1: print(f"{name}: anchor count {n}, SKIP"); continue
    F.write_text(orig.replace(a, b))
    r = subprocess.run(["timeout", "-k", "5", "100", "setsid", sys.executable, sys.argv[1]], capture_output=True, text=True)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print(f"{name}: {'KILLED' if r.returncode else 'SURVIVED'}" + ("".join("\n    " + l[:300] for l in fails)))
F.write_text(orig)
