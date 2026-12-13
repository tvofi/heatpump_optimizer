Fix review: blocked a1d773fa36ec4a8a53c2fc2276dc61d6dc71d52e code-red: tests / mutation is red at this head on the 12 sites this diff added, still unpinned; the repair adds no tests/mutation_ledger entry

bus-nonce: 62dc27ec2e1f1df672569e51f50683a1

Round: 3 (delta review over ec0ef573f3930b7afd2be3441c417a7729634838).

## Block

- `tests / mutation` (job 151188055629) is a required check in `merge_train.py owed-reds`. At a1d773fa it concluded failure with `MUTATION TABLE REFUSED -- 493 unpinned site(s) against 483 at the ratchet base fdd6a273a1afb2b0e45aa914144be618a33c3084, 12 of them added by this diff` (ev/mutation_head_refusal.txt lists the 12 `ADDED UNPINNED` sites in config_flow.py, coordinator.py, dhw_charges.py and silent_mode.py). The head is red on a required check, so no merge verdict can carry (C8).
- The brief's item (3), "the 12 unpinned mutation sites the diff added are pinned", does not hold at this head. The fixer's own delta (`git diff f401b6e3 a1d773fa`, ev/fixer_delta.diff) changes 3 files: coordinator.py, dhw_charges.py and tests/guard_pins.py. It changes 0 files under `tests/mutation_ledger/`.
- ci-autofix.md's wait does not cover this. At the previous head ec0ef573, `tests / mutation-autofix` (job 151163274719) went red with `skip-measure-failed -- THE REPAIR DID NOT HAPPEN. No commit will be pushed ... Pin the new sites yourself` (ev/mutation_autofix_ec0ef573.txt). The round-2 verdict named these 12 sites as owed a pin by the fixer. The body's `## Red checks` still says each site is "pinned by `mutation-autofix`".
- Fix: at the head, run `python3 tests/mutation_table.py --pin-killed --base origin/main` and commit `tests/mutation_ledger/`. Give any site no driver kills a killing check or a `survivor_triage`, not a deletion. If mutation-autofix at a1d773fa pushes the pins first (its mutation-pins shards were still running at verdict time), the head moves and this verdict lapses with it.

## Findings

- Note: test-fixture: the five re-targeted guard pins (`_svg_capped` and `_mpo_dhw_floor_level`) now plan on a 0.125 kW nameplate. The config flow's `heat_pump_max_power` field accepts only 1–20 kW (`config_flow.py:1842`, `_number(1, 20, 0.5, 'kW')`), so the fixture is not a configuration a user can enter. The guarded `optimal_dhw > 0.1` sites (optimizer.py:6091/6148/6154) are still reachable on a valid setup: a clamped install whose floor is 0 (or a small learned floor) has `runs.off_under_floor` leave a 0.1 kW cap usable, and `run_levels` then returns run power 0.1. So these are not dead code to retire, and the re-target is an acceptable stand-in for the comparisons the pins guard. Carry: dismissed: the pinned comparisons and their mutation proof are unchanged and reproduce at this head; the fixture's nameplate is a test input, and a valid-config fixture would change no pin's verdict

## Evidence

- Head: PR head re-read through REST at verdict time = a1d773fa36ec4a8a53c2fc2276dc61d6dc71d52e (ev/HEAD.txt). Scope: delta, per the packet's `## Review scope` line. a1d773fa merges the fixer's f55d4caa into f401b6e3. f401b6e3 is the bot's `ci: merge main` of 2757ee47 (#4254) into ec0ef573, which `git show --cc` shows conflicting only in `tests/closures.json` (a union) and `tests/structure_budgets.json` (ev/bot_merge_f401b6e3.diff). The diff the fixer wrote is `git diff f401b6e3 a1d773fa`: two docstring splits and tests/guard_pins.py. That production delta is prose only, so no widening of the review was owed.
- Prior block 1 (doc_claims comment ratchet): resolved. `tests/doc_claims.py` at the head prints `ok ... comment ratchet` and `ALL 473 checks PASSED`, rc=0 (ev/doc_claims_head.log).
- Prior block 2 (guard_pins 5 of 602): resolved. `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head prints `ALL 602 GUARD PIN CHECKS PASSED`, rc=0 (ev/guard_pins_head.log). Mutation proof re-run here, each mutant in its own worktree at the head, `optimal_dhw > 0.1` changed to `>= 0.1`:
  - optimizer.py:6091 gives `FAIL R11-D3-PINS-solver deb28126` and `1 of 602 GUARD PIN CHECKS FAILED` (ev/mut_6091.log).
  - optimizer.py:6148 gives `FAIL ... 4e5a67b9` plus `FAIL R11-MUTPIN-optimizer ac159d7b`, `2 of 602` (ev/mut_6148.log).
  - optimizer.py:6154 gives `FAIL ... ed5e3ec5` plus `FAIL R11-MUTPIN-optimizer 24899d07`, `2 of 602` (ev/mut_6154.log).
  - These match the body's `## Mutation proof` exactly. The five pins stay in place and none is deleted. With the fixture reverted (ec0ef573) the five fail (round-2 verdict, job 151151625195).
- CI at this head: all four `tests / fast (3.14, n/4)` shards concluded success. That includes shard 3, which was red at ec0ef573 on the two repaired scripts; `tests/features_plan.py` was green there too. Reds at verdict time: `tests / mutation` (owed, above) and `gate` (aggregate). Still running: `tests / closures`, `tests / coverage`, `tests / mutation-pins (1..3)` (ev/checks_at_verdict.txt). The last classify line before the verdict was `19:16:49 rc=3 WAIT a1d773fa36ec4a8a53c2fc2276dc61d6dc71d52e pending: gate red: none`, from about 30 minutes of polling (ev/classify.log). The verdict does not wait further because the owed red has concluded at this head.
- Round-note probe: `vacuous_probe.py --repo . --head HEAD --base <merge-base> --body <PR body>` printed `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (7 line revert(s), 0 hand-owed)` (ev/vacuous_probe.log).
- D12: this round's production delta is two docstring splits and reaches no D12 axis. The round-2 matrix review stands.
- Structure: every key of `tests/structure_budgets.json` at the head is at or below origin/main 448d4ad1, with no raise (ev/budgets.txt).
- Step 5: VERSION, manifest.json, RELEASE_NOTES.md and both claim files are unchanged in the three-dot diff from the merge base.
- Step 13: `git merge-tree --write-tree origin/main a1d773fa` gave rc=0 with no conflict (ev/merge_tree.txt); origin/main was 448d4ad113fb51cbe2f724f69d3194282d7a5e78.

## Friction

- `review_packet.py render` wrote an untracked `.git\n/hpo-unread.json` (a directory name with a trailing newline) at the checkout root. The session's stop hook then asked for it to be committed. It was deleted, not committed (ev/friction_note.txt).
- `review_packet.py` and its classify subcall reached GitHub GraphQL first, which is refused in this environment (`REFUSE head-ready ... HTTP 403`). The standalone `merge_train.py classify` read the head through REST.
