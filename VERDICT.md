Fix review: merge 9aeab5929c9a35e3a6579363bb1ef45448c84218

bus-nonce: 3efa41610e7e5e15281b14109e3ae708
pending-ci: gate

Round 1 (first review; no reviewed head).

## Notes

- Note: owner-ruling: the body itself records "Pending owner confirmation": the workflow's prior comment made narrowing what the push leg extracts an owner ruling (r11-hotfix-codeql-python-hang). `.github/workflows/` is code-owned by @tvofi in `.github/CODEOWNERS`, so the owner's approving review the merge already requires is that ruling; no mandate or RULINGS.md entry found at the head. Carry: dismissed: the code-owner review required at merge is the ruling
- Note: figure: the body's `tests/features.py` size range (105810-105814 lines over the last eight commits) was measured at 908956ba3c; at today's origin/main the same enumerator prints 105813-106928 lines, 4682985-4744491 bytes (ev/features-size.txt). Not a defect in the change. Carry: dismissed: snapshot at the body's stated base, main has moved

## Findings

- Residual: the push leg without `tests/features.py` is unmeasured (the body says so; no local CodeQL CLI, and a PR run ignores `tests/**`). The next-largest module, `tests/entities.py` (2,170,568 bytes), took 860065 ms to extract in job 141720450998 and stays in the push analysis; whether the query evaluation still stalls at 6/52 without features.py is not established by this PR. The 165-minute cap is kept until measured. Carry: dismissed: the first python push job on main after merge is the measurement the body names, and a red there is a main red

## Evidence

- Head: PR head read live = 9aeab5929c9a35e3a6579363bb1ef45448c84218 at verdict time (ev/HEAD.txt, ev/pr.txt). Roles current: `git diff merge-base...origin/main -- dev/governance/roles/` empty.
- Merge: `git merge-tree --write-tree origin/main 9aeab592` exit 0 (tree 1b179e84ff), no conflict.
- Scope: `tests/closure.py select --diff <merge-base>` at the head prints `MODE: SCOPED -- 3 script(s) run, 33 scoped out`, matching the body.
- Step 1 mutation proof, re-run in a detached worktree at the head, `PYTHONPATH=tests/hastub python3 tests/entities.py`, codeql lines kept (ev/mut-*.txt):
  - head: all 11 codeql.yml checks ok.
  - M1 codeql.yml restored to origin/main (the fix removed): FAIL `every run ignores tests/features.py ...` [full-run list=['.claude/workflows/*.js']]. Killed.
  - M2 full-run list widened to `tests/**` in place of the exact path: 3 FAILs (JS-parse check, new features.py check, PR-list shape check). Killed.
  - M3 full-run list adds `dev/**`: same 3 FAILs. Killed.
  - M4 PR list drops `tests/features.py` (its shape no longer the full list plus tests/** and dev/**): FAIL on the PR-list shape check. Killed.
  - Worktree restored clean after the runs (ev/mut-restored.txt empty). No survivors.
- Step 3 null control: M1 is the body's null control (main's workflow) and reads the new check FAIL, so the check moves under its own perturbation.
- Steps 4/5: diff touches no golden, claim file, VERSION, manifest or RELEASE_NOTES.md (three files: codeql.yml, tests/entities.py, dev/programme/delivery/3981.md).
- Step 8 figures re-derived from the job API and logs (ev/figures-jobs.txt, ev/figures-extract.txt): jobs 141720450998 (908956ba3c), 141716422850 (fd489d1698), 141716591608 (bf747c89da) all `cancelled`, started-to-completed about 165 min; features.py extraction 3196987 / 3250597 / 3299176 ms of 3303.01 / 3343.55 / 3340.86 s for 2821 modules; last progress line `[6/52 eval ...]` at 09:42:12Z / 09:37:50Z / 09:38:44Z. All match the body. Job 141483050113 (1d9255838f) and the 120-cap rows not re-derived.
- Step 6 class: largest tracked .py files at origin/main (ev/largest-py.txt): tests/features.py 4.69 MB, tests/entities.py 2.17 MB, then 0.78 MB and below; extraction top-5 in job 141720450998 (ev/extract-top5-141720450998.txt): features.py 3197 s, entities.py 860 s, next 18.6 s. One dominant seam; the second is the residual above.
- paths-ignore effective for the python extractor: the PR leg already ignores `tests/**` and completes, which is the existing evidence it honours paths-ignore.
- Step 14: no budget, closure, ledger or score moved.
- Step 16: not applicable (no actuator path).
- CI at this head: `merge_train.py classify 9aeab592 --pr 3981` polled from 12:44Z to 13:59Z UTC, every run rc=3 `WAIT 9aeab5929c9a35e3a6579363bb1ef45448c84218 pending: gate red: none` (ev/classify.log, ev/classify-last.txt). The two `gate` failures on the check-runs list are the `CI edit` runs 46420599394 and 46422332299, each printing `FAIL run(s) [46420600126] at this head are still being judged; their gate decides`. `tests / nightly-status` reads failure; it is not in the `owed-reds` set, so it is neither answered nor a block (ev/check-runs.txt).
- Red checks: none owed at this head.
