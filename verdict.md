Fix review: merge 39f6b9a2e3d747c16a1597ab9d93e93e174743c0

bus-nonce: 7e41576fe7117601deba5a8b94f13583
pending-ci: gate

## Scope

Round 2. This is a delta review over the reviewed head 64e893421b5939679c75b4686a79acd83f4587e6, by the packet's `## Review scope: delta`. The delta touches `tools/ci/codescan_wait.py` only, so it does not reach `custom_components/` and does not widen the review. D12 is not reached, and the `--kernels` run is not owed.

## Previous finding

Round 1 blocked on `harness: fixture-not-production-shape`. It is resolved:

- The rule now reads a carried-over leg as one whose `started_at` falls strictly before the listed run's `run_started_at`.
- I re-fetched six live jobs listings myself through REST at review time. They are runs 48272629671 and 48023103397, at attempts 3 and 4 and at `filter=latest`, each beside `actions/runs/<id>/attempts/<n>`. I replayed them through the head's `settled`/`legs_uploaded`.
- All six read `settled True`, legs `['actions', 'javascript-typescript', 'python']` (ev/replay-live-at-head.txt). At 64e89342 the same shape read `settled False`, `legs []`.
- The live codeql rows match self-test fixture checks 25 to 27 field for field: job ids, `run_attempt`, `started_at` and `run_started_at`.
- Check 26's real attempt-2 stamp (09:39:25Z) matches the live `attempts/2` (ev/run48272629671-attempt2-started.txt).

## Findings

- Residual: a hand mutant on line 120 survives the self-test (ev/mutants-at-head.txt `drop-began-guard`). It removes the job-side `began is not None` guard. The body says "an absent, unreadable or zoneless stamp on **either** side carries nothing over", but only the run side is pinned (check 27). Under the mutant, a completed job whose `steps` key is present and whose `started_at` is missing raises TypeError instead of falling through to its step rows. That turns a pass into a crash, which is stricter and never a false pass. GitHub lists `started_at` on every completed job in all six live listings. Carry: dismissed: the mutant can only fail closed on a shape GitHub did not produce, so it weakens no gate; a one-line test can pin the job side when the file is next touched

## Evidence

- RESULT: head reviewed 39f6b9a2e3d747c16a1597ab9d93e93e174743c0 (ev/HEAD.txt); the PR's live head reads the same through REST. Carry: dismissed: evidence, not a finding
- RESULT: `python3 -I tools/ci/codescan_wait.py --self-test` at head: 28 checks, 0 failed (ev/selftest-head.txt). This matches the body. Carry: dismissed: evidence, not a finding
- RESULT: hand mutants at head (ev/mutants-at-head.txt), 12 in all: 10 killed, 1 survivor, and 1 equivalent survivor that is not counted. Carry: dismissed: evidence, not a finding
  - Killed, by the self-test going red or crashing: `<`→`<=` (check 27's equal row), compare→True, compare→False, the tz guard dropped, the no-`steps`→False change, `source()` passed `run_attempt`, `run()` passed None, the success gate dropped, the run-side None guard dropped, and the ValueError swallow dropped.
  - Survived: `drop-began-guard` (see Findings).
  - Equivalent survivor: `nostamp-guard`.
- RESULT: `mutant_run.py --list` at head lists line-level mutants on the diff (ev/mutant-list.txt is the run's output). The body's 13 production PROOF lines were not re-run. Per fix-review step 11 I cite CI instead: `tests / mutation` success at this head (packet digest). Carry: dismissed: evidence, not a finding
- RESULT: vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). Carry: dismissed: evidence, not a finding
- RESULT: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (ev/merge-tree.txt). Carry: dismissed: evidence, not a finding
- RESULT: VERSION, the manifest, RELEASE_NOTES.md and tests/golden/ are untouched over the three-dot range (ev/version-claims-untouched.txt is empty). The PR diff is `tools/ci/codescan_wait.py` and `dev/programme/delivery/4199.md` only. Carry: dismissed: evidence, not a finding
- RESULT: `tests / nightly-status` reads failure in the packet digest. It is outside `merge_train.py owed-reds` (ev/owed-reds.txt, 22 names), so it is neither owed an answer nor a block. Carry: dismissed: evidence, not a finding
- RESULT: `ubuntu-latest` runs `pr-contract` on its system python, 3.12. `datetime.fromisoformat` accepts the `Z` suffix from 3.11, and the self-test ran here on 3.14.7. Carry: dismissed: evidence, not a finding
- RESULT: `merge_train.py classify <head> --pr 4199` polled from 14:50 to 15:17Z, about 60 s apart. Every run printed `WAIT 39f6b9a2... pending: gate red: none` (ev/classify.txt). No red at this head. The verdict returns with `pending-ci: gate` for the relay to post once CI is green. Carry: dismissed: evidence, not a finding
