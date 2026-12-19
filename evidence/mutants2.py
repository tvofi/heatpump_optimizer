# Reviewer-built mutant driver (round 2): the round-1 mutants M1-M10 on
# tools/coverage/coverage_tree.sh, each applied on top of macshim's macOS
# descendant-detection stand-in, run against crv_harness2.py's slice.
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from macshim import shim
F = Path("tools/coverage/coverage_tree.sh"); orig = F.read_text(); base = shim(orig)
M = {
 "M1 plain nproc": ("env -u OMP_NUM_THREADS -u OMP_THREAD_LIMIT nproc", "nproc"),
 "M2 sort by plan position only": ("sort -t$'\\t' -k1,1n -k2,2n", "sort -t$'\\t' -k2,2n"),
 "M3 no plan_view+doc_claims unit": ('k = ($2 == "plan_view" || $2 == "doc_claims") ? "plan_view+doc_claims" : $2', 'k = $2'),
 "M4 delete walls.tsv writer": ('"$OUT/scripts.tsv" > "$OUT/per/walls.tsv"', '"$OUT/scripts.tsv" > /dev/null'),
 "M5 drop reused walls carry": ('$2 == "reused" { if ($1 in b) print $1 "\\t" b[$1]; next }', '$2 == "reused" { next }'),
 "M7 untimed before timed": ('(wt[k] < 0 ? 1 : -wt[k])', '(wt[k] < 0 ? -99999 : -wt[k])'),
 "M8 serial when lanes>1 ignored queue (lanes forced 1)": ('if [ "$lanes" -eq 1 ]; then', 'if true; then'),
 "M9 lane failure ignored": ('measure "$(cat "$q.taken/${f##*/}")" || return 1', 'measure "$(cat "$q.taken/${f##*/}")" || true'),
 "M10 wait rc ignored": ('[ "$rc" -eq 0 ] || exit 1\n}', 'true\n}'),
}
try:
    if "BASE" in sys.argv[2:]:
        F.write_text(base)
        r = subprocess.run([sys.executable, sys.argv[1]], capture_output=True, text=True)
        print(f"BASE (head + shim): rc {r.returncode}\n{r.stdout}")
    for name, (a, b) in [i for i in M.items() if i[0].split()[0] in sys.argv[2:]]:
        n = base.count(a)
        if n != 1: print(f"{name}: anchor count {n}, SKIP"); continue
        F.write_text(base.replace(a, b))
        r = subprocess.run(["gtimeout", "-k", "5", "300", sys.executable, sys.argv[1]],
                           capture_output=True, text=True)
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        print(f"{name}: {'KILLED' if r.returncode else 'SURVIVED'}"
              + "".join("\n    " + l[:240] for l in fails), flush=True)
finally:
    F.write_text(orig)
