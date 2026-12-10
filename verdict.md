Fix review: merge 154661aa3c87ee37673a2d43f55bc8a2974516f8

bus-nonce: b08fedb83e1209fc17da111b5328a375
pending-ci: gate

Note: citation-offset: the RCA cites `committed = table["closures"]` at `tests/closure.py:2413`; at `513331e0b9` it is line 2414 (the cited range 2490-2495 and the other anchors resolve). Carry: dismissed: one-line offset in an analysis document, anchor unambiguous
Note: root-cause-unanswered: `tests / closures` (owed) concluded failure at this head (job 149471815705, 20:26Z, SCOPE_CASE scoped) with `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`. This is main's own red, the defect this RCA analyses: origin/main `3fe682eb28` has no `verify_eight` in `tests/closure.py`, and this diff touches neither `tests/entities.py` nor the closure table. The body's `## Red checks` reads `none`, but by `ci-autofix.md` an UNDER-SCOPED red is answered by naming it. The verdict is posted only once the head re-runs green after the hotfix lands. Carry: dismissed: inherited from main, repaired by hotfix r11-hotfix-closures-verify-eight, not by this PR

## Findings

- Note: figures-unlisted: the body's `## Figures` reads `none` while the body and the RCA's section 3 quote measured figures (20 red closures jobs, 17 PRs, 1147 runner-min, 8.1 h, ~910 runner-min, 13.6 ms). They have no enumerator in the tree. The review re-derived only the parts listed under Evidence. Carry: dismissed: paperwork on an analysis-only PR, no code depends on the figures; round-end triage reads the RCA

## Evidence

- Round 1 at head `154661aa3c87ee37673a2d43f55bc8a2974516f8`; PR author `hpo-author[bot]`, state open, live head equals the dispatched head.
- Diff (three-dot from merge base): `dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md` (+206), `dev/programme/delivery/4229.md` (+1). No production, test, harness, budget, closure, claim or golden file touched; `VERSION`, manifest and `RELEASE_NOTES.md` untouched.
- `git merge-tree --write-tree origin/main <head>`: exit 0, merges cleanly.
- Step 1 mutation proof: n/a. No production line in the diff. `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Steps 2/3/4/6/9/16: n/a. There is no finder harness, no null-control claim on code, no fixture movement, no D12-reachable change (nothing under `custom_components/` or `www/`) and no actuator path. These dispositions are evidence, not findings. Carry: dismissed: evidence, not a finding
- Step 8 re-derivations of the RCA's claims:
  - `ci_predict.py --base 69dce95ccd` at `0cd09e404c` prints `PREDICT tests / closures INERT READS tests/entities.py: tools/audit/seat/verify_eight.py (a new file beside 60 it lists)` and names `--apply-inert`. At `4c658176d0` it predicts only `governance / wave-script` (ev/ci_predict-*.txt). Reproduced as stated.
  - At `513331e0b9`: `closure.is_inert("tools/audit/seat/verify_eight.py")` is True and the file is not in `INERT_EXCEPT`. `tests/entities.py:37708-37709` holds `_PYC_SEAT` with the literal `Path("tools/audit/seat/verify_eight.py")`. `ci_predict.py:283` is `inert_siblings`, whose docstring carries the quoted "not mistaken for a glob". `ci_predict.py:1577-1578` is the INERT_EXCEPT advice. `prepr.sh` 645-652 names `--apply-inert` as the pre-push repair. The commit subjects of `4c658176d0` and `0cd09e404c` match.
  - Job 149018300757 log has `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list` at 10:13:32Z. Job 149069515100 log names `tools/audit/seat/verify_eight.py` at 10:42Z (ev/job-*.txt).
  - #4218 `merged_at` 2026-12-10T11:47:23Z, merged by the owner, as stated.
  - Not re-derived: the section-3 cost table counts (20 jobs, 17 PRs, 1147 min, 18 autofix failures), the 13.6 ms measurement and the P(recurrence) estimate. The RCA labels the last of these as the seat's estimate.
- Step 10: the body routes both proposals to round-end triage under the instrument freeze, with no live owning group. The `## Friction` item carries `dismissed:`. carry_audit at head: `1 routed, 0 unrouted, 0 bad destination(s)`.
- Step 11: owed-reds set read via `merge_train.py owed-reds`. `tests / nightly-status` is red but outside the set, so no answer is owed. `gate` concluded failure while `tests / closures` and `governance / instrument-self-tests` were in progress. `merge_train.py classify ... --pr 4229` read `WAIT ... pending: gate red: none` throughout the bounded wait.
- Live checks at 20:47Z: `governance / instrument-self-tests` success; `tests / closures` failure (above, ev/closures-149471815705-tail.txt); `tests / nightly-status` failure (not owed); `gate` re-queued. classify last read `20:46:51 rc=3 WAIT ... pending: gate red: none` after ~30 min of polling, hence `pending-ci`.
- CI not re-run (heavy runs cited, not repeated).
