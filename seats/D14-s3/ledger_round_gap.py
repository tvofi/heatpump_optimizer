"""D14-s3 M1/M5: a closed round whose judge record is not in the tree reads as a clean ledger.
Metric: fold_ledger.check violations with round 12's record absent, vs with a one-survivor record planted; and classes the ledger says gained in R12 vs classes named by open R12 issues.
Command: python3 dev/audit/rounds/round13/D14/s3/ledger_round_gap.py   (no PYTHONPATH needed)
Expected: violations_absent=0, violations_planted=1, ledger_r12_classes=2, issue_r12_classes=16, absent=16, minted_absent=4. Exact.
Hooks: tools/audit/fold_ledger.py:check. Perturbation: `judge_files` gains one record naming R12 D0-s1-99.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; any machine; counts only."""
import sys, json, glob, tempfile, pathlib, io, contextlib, os
R = pathlib.Path(__file__).resolve().parents[6]; sys.path.insert(0, str(R / "tools/audit"))
import fold_ledger as fl
# Class ids in the titles of the open round-12 issues handed to this seat (#4730..#4772, `[R12-<class>]`).
ISSUES = """I5 N-duplicated-rule I4 N-comment-style N-entity-metadata N-log-flood N12-scope-mismatch N-confounded-learner
N-restore-race P8 N12-feature-ungated N-move-stale-path N-shared-config P7 N12-objective-shape N12-reset-scope""".split()
def check(files):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): rc = fl.check(str(R), None, files)
    L = b.getvalue().splitlines(); return rc, int(L[-1].split()[1]), L
here = sorted(glob.glob(str(R / "dev/audit/rounds/round*/JUDGE.json")))
major = int((R / "VERSION").read_text().split(".")[0])
L = json.loads((R / "dev/audit/config/bugclasses.json").read_text())
got = [k for k, v in L.items() if isinstance(v, dict) and (v.get("per_round") or {}).get("R12")]
rounds = {json.load(open(f))["round"] for f in here}
rc, n, out = check(here)
print(f"RESULT closed_round={major} round"); print(f"RESULT judge_records={sorted(rounds)} rounds")
print(f"RESULT violations_absent={n} violations rc={rc}")
p = pathlib.Path(tempfile.mkdtemp()) / "JUDGE.json"
p.write_text(json.dumps({"round": 12, "verdicts": [{"id": "D0-s1-99", "verdict": sorted(fl.SURVIVES)[0], "class": "P1"}]}))
rc2, n2, out2 = check(here + [str(p)])
print(f"RESULT violations_planted={n2} violations rc={rc2}", [x for x in out2 if "R12" in x][:1])
print(f"RESULT ledger_r12_classes={len(got)} classes", got); print(f"RESULT issue_r12_classes={len(ISSUES)} classes")
print(f"RESULT issue_classes_absent_from_ledger_r12={len([i for i in ISSUES if i not in got])} classes")
print(f"RESULT minted_absent={len([i for i in ISSUES if i not in L])} classes", [i for i in ISSUES if i not in L])
print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
