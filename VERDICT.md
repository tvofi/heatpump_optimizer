Fix review: merge 08914c96e1155a180187a5b767ecaeb0839dfa6d

bus-nonce: 0005c3630c039763793f3161c405df58

Review round: 1 (first round, full scope; no reviewed head). Diff is tests-only: `tests/manual_plan.py` (new `test_boundaries`), 10 new `killed_by` ledger rows, 1 retired `survivor_triage` row, 1 retired survivor-register row, 1 delivery line. No `custom_components/` or `www/` line changes.

## Evidence

- RESULT mutation proof at head (`ev/mutant_run_head.txt`, spec `ev/spec.json`, my own spec of all 11 sites at their current lines): `SURVIVED NULL`; all 11 mutants `KILLED` (L99 `_parse_dt GUARD_OFF`, L128 `parse_channel GUARD_OFF 1375fd1e`, L136 `GUARD_OFF 6aa15d4b`, L152 `CMP_BOUND`, L194 `is_expired CMP_BOUND`, L220 `channel_pins CMP_BOUND`, L236 both `CMP_BOUND` sites, L238 `RETURN_DEL`, L318 and L329 `build_override CMP_BOUND`).
- RESULT with the PR's tests reverted (head tree, `tests/manual_plan.py` from base 0f62c9d2cc; `ev/mutant_run_tests_reverted.txt`): the 7 sites the new checks claim all `SURVIVED`, and the 4 drained pins (L136, L236 a and b, L238) stay `KILLED` by the existing checks. That is the body's split: no pinned new-check test passes with the change reverted.
- RESULT per-mutant failing checks (`ev/per_mutant_fail_lines.txt`): each of the 7 new-check mutants fails exactly the check its ledger reason names, for the reason the body states. For example, L220 fails with `got 'IndexError: list index out of range'` and L329 with `stored 2026-01-15T20:00:00+00:00 for 2026-01-15T21:00:00+01:00`. The L136 drained pin is killed because the script crashes on an uncaught `TypeError: string indices must be integers` (rc 1, no FAIL line), not by a named check. It is still a behaviour kill: the guard's ManualPlanError becomes a TypeError. The pin came from the drain, not from this PR's checks.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT cheap checks at head (`ev/cheap_checks.txt`): `STRUCTURE RATCHET PASSED`; `env_drift.py --all` `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`; `git diff --stat` of base...head over `VERSION`, `custom_components/`, `RELEASE_NOTES.md` and `tests/golden` is empty; `closure.py select --diff 0f62c9d2cc` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`; `mutation_table.py --normalize` leaves `git status --short` empty. `tests/manual_plan.py` at head: `ALL 144 manual plan checks PASSED`.
- RESULT merge: `git merge-tree --write-tree origin/main 08914c96e1` rc 0 (`ev/merge_tree.txt`), so there is no conflict.
- RESULT CI: `merge_train.py classify 08914c96e1 --pr 4162` prints `GREEN 08914c96e1155a180187a5b767ecaeb0839dfa6d pending: none red: none`, rc 0 (`ev/classify.txt`). The only red in the packet's digest is `tests / nightly-status`, which is not in the `owed-reds` set (`ev/owed_reds.txt`), so no `## Red checks` answer is owed.
- RESULT head: the live PR head read over REST is 08914c96e1155a180187a5b767ecaeb0839dfa6d, the head I measured. `review_packet.py` refused `head-ready` only because GraphQL is unreachable from this seat; I re-read the checks via classify.
- RESULT D12: no production line changes, so no D12 axis row is reachable. The body's input-axis table matches the checks in `test_boundaries`. I agree no matrix row is owed.
- Finder's harness: the finding is the mutation table's survivor list. Its instrument (`mutant_run.py` over `tests/manual_plan.py`) is what I re-ran above. No other harness is named.
- Figures re-derived: 11 sites killed (above). Survivor-triage directory absent at head (confirmed). The "survivor rows 0 at head" figure does not hold; see Findings.

## Findings

- Note: stale-figure: the body's figure "`grep -c heatpump_optimizer/manual_plan.py tests/mutation_survivors.json` reads ... 0 at head" reads 1 at 08914c96e1. Main added a row `manual_plan.py:ManualOverride.is_expired CMP_BOUND 3514ea5b` (head bd8cfa6d) after the branch's earlier merge, and this PR pins that anchor (killed_by 3514ea5b). Harmless: no check refuses a survivor row whose anchor is pinned (`tests/mutation_table.py:1475-1477`), and nightly `record_survivors` drops it (`tests/mutation_table.py:1518-1520`, run at `.github/workflows/nightly.yml:425`). Carry: dismissed: paperwork only; the nightly record_survivors pass retires the row automatically, and no check reads it as a disposition

## Friction

none
