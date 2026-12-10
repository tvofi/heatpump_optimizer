Fix review: merge d4d424e764a4734c0f7ef335f231a0cdc6af336d

bus-nonce: 1c293a003964a87c91716cce908858c6

## Notes

Note: ci-red-inherited: classify prints `RED d4d424e7… introduced: 2` on two governance / instrument-self-tests steps ("Show a planted owner-only canary reaching no public path of the audit pipeline", "Show the self-tests outside tools/audit/seat/ refusing their own fixtures"). Neither is in `merge_train.py owed-reds`, and both are red the same way on main's own push run at this PR's merge base 44bcd608 (job 148764349723, ev/main_base_push_job_148764349723.json). Locally, `check_scopes.py --self-test --repo .` exits 1 at both the base and the head, with the same `default invocation: live rc=1` line (ev/cs_base.tail.log, ev/cs_head.tail.log). The diff (tests/guard_pins.py, one delivery row) touches neither instrument, so this red belongs to main and is not this PR's. The relay holds a merge over a red (C8). Carry: dismissed: main's own red at the merge base, the orchestrator's to repair on main, not this PR's finding

## Findings

none

## Evidence

- Round 1, full scope. The head re-read by REST is d4d424e764a4734c0f7ef335f231a0cdc6af336d, the same SHA as the body's head. The role diff from the merge base to origin/main is empty.
- `git merge-tree --write-tree origin/main <head>` returns rc 0, so the branch merges cleanly. The three-dot diff from merge base 44bcd608 to the head leaves VERSION, the manifest and RELEASE_NOTES.md untouched, and touches no goldens or claim files.
- At the head, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 576 GUARD PIN CHECKS PASSED`.
- Null control: with the merge base's tests/guard_pins.py, the same command fails with rc 1 and `KeyError: 'Buffer tank: 35 L'`. That reproduces the red this PR repairs on main.
- Mutation proof: three hand mutants of topology.py render_text_summary's tank heading (lines 915-916), each restored after its run (ev/m_*.log):
  - `is_store` → `True`: both pins fail, `2 of 576` failed, rc 1.
  - `is_store` → `False`: the new pin fails, `1 of 576` failed, rc 1.
  - revert to the pre-#4196 heading: both pins fail, `2 of 576` failed, rc 1.
  These match the body's figures.
- The two_tank arm ("Heat pump tank") is outside this diff. It is pinned already, at tests/features.py:14454 and tests/features_surface.py:3206-3211.
- vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- closure select prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, which matches the body (doc_claims, entities, guard_pins).
- `tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- `env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`.
- doc_claims prints `ALL 462 checks PASSED`.
- entities hit my local 200 s timeout before it finished. I did not re-run it locally; I cite CI for it instead.
- D12: the diff writes nothing under custom_components/ or www/, so no matrix is owed. The new pin drives both arms of the `is_store` axis of the heading.
- CI at the head:
  - Owed-reds contexts that have concluded are all green: tests / mutation, typing, fast 2/4-4/4, briefs, closure-scope, arch-instrument, browser, arch-score, codeql, hassfest, validate-hacs, governance env-matrix/policy-docs/wave-script.
  - tests / fast 1/4, coverage and closures were still in progress at the verdict.
  - tests / nightly-status is red. It is not in owed-reds and grades main.
  - The `gate` aggregate is red on the inherited instrument-self-tests steps; see the Note.
- Finder's harness: none named. This is a stale-test-pin hotfix, and main's red guard_pins run is the finder.
