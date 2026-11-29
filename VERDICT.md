Fix review: merge e40167a88b7613eb2a91bd1253a818719509646a

bus-nonce: 4eed3eb2f4763a96b47044b9166463e7
pending-ci: gate

## Round

Round 3, a delta review under fix-review step 12. The last reviewed head is `f0b3699d7d` (verdict `8f6d731a85`, `blocked prior-finding-open`). `review_carry.py f0b3699d7d e40167a88b` prints `FRESH-REVIEW` because the branch's own commits `62f91662e9` and `dd63503ab9` change its content (`ev/review_carry.txt`). The delta is `git diff f0b3699d7d e40167a88b` (`ev/delta.diff`). It touches four files: a 2-line docstring in `custom_components/heatpump_optimizer/inputs.py`, two new files under `dev/audit/harnesses/`, and two `tests/closures.json` entries.

## Prior findings

- Code (C5), the `entry_reader` docstring that called it "the one place" the two staleness options reach a reader: resolved. The docstring at `inputs.py:1015-1018` now names `pump_arbiter._reader` as the arbiter's own place. `grep -rn 'InputReader(' custom_components/` at the head still returns exactly two constructors, `inputs.py:1020` (`entry_reader`) and `pump_arbiter.py:744` (`_reader`). Both pass `enabled=` and `scale=` from an `EntryConfig`, so the new docstring is true. The four coordinator readers are at `coordinator.py:5244`, `:6658`, `:9104` and `:9747`, and all of them go through `entry_reader`. The PR body's first bullet now names both constructors too, and its claim that the arbiter reads "from its own `EntryConfig`" matches `pump_arbiter.py:741-748`, where `cfg = EntryConfig.from_mapping(config)`.
- Harness (step 9, fixer.md step 18), the two out-of-tree ports: resolved. Both are landed: `dev/audit/harnesses/r11_inputs_freshness_current_weather.py` and `dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py`. Both are classified under `tests/closures.json` `inert_reads` / `tests/harness_headers.py`. At the head, `closure.orphan_files()` returns `[]` and `tests/harness_headers.py` reads `ALL 112 HARNESS HEADER CHECKS PASSED` (`ev/head_checks.txt`).

## Evidence

- Head reviewed: `e40167a88b7613eb2a91bd1253a818719509646a` (`ev/HEAD.txt`), the same head the PR body's `## Head` names.
- Role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge with main: `git merge-tree --write-tree origin/main e40167a88b` exits 0 (`ev/merge_tree.out`).
- Mutation proof (step 1): the production delta since `f0b3699d7d` is two docstring lines, with no code line (`ev/prod_delta.txt`). No mutant can be drawn from it. The previous round re-ran the full `tests/features.py` on byte-identical code, and its R1 (`scale=` deleted) and R2 (`enabled=` deleted) both failed their named checks. That proof stands at this head, and I did not re-run it.
- Ported harnesses, run with `PYTHONPATH=tests/hastub` in detached worktrees at the merge base `b34a7a2386` and at the head (`ev/harness_ports_base_head.txt`):
  - current_weather port at the base: `wind_mismatch_hours=72 (of 72)`, `booked_planned_wind_h30=10.0`, `outdoor_sibling_mismatch_hours=0`, `h0_match=1`.
  - The same port at the head: `wind_mismatch_hours=0`, `booked_planned_wind_h30=40.0`, `outdoor_sibling_mismatch_hours=0`, `h0_match=1`.
  - Perturbation: `--perturb covering` at the base reads `wind_mismatch_hours=0` and `booked_planned_wind_h30=40.0`, so the harness moves under its own perturbation and is not void.
  - outdoor companion at the base: `step0_outdoor_spread_K=0.000`, `step4_outdoor_spread_K=0.000`.
  - The same companion at the head: `step0_outdoor_spread_K=35.000`, `step4_outdoor_spread_K=0.000`.
  - Null arms: the companion's `unset_` arms read `0.000` at both ends.
  - Every figure the body quotes for the two ports re-derives.
- Disclosure (step 9): the current_weather port is the fixer's. It renames `cmod._covering_index` to `cmod.covering_index` against the round's `D14/s2/current_weather.py`. The companion is described in its header as a reviewer's revision of the fixer's unkept probe. Both are instruments built in the PR, not the finder's harness, and both are disclosed as such.
- Metrics at the head: `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`. `tests/closure.py select --diff b34a7a2386` reads `MODE: SCOPED -- 30 script(s) run, 5 scoped out.` (`ev/head_checks.txt`). The only metric file the delta moves is `tests/closures.json`, which gains two inert entries. That movement is earned, because it classifies the two files the delta adds (step 14).
- Version and claims (steps 4 and 5): the three-dot diff contains no `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `claimed_drift.txt` or `card_claimed_drift.txt`.
- Owed-reds set: `ev/owed_reds.txt`.
- CI: see `## CI`.

## CI

- `merge_train.py classify e40167a88b --pr 3930` printed `WAIT e40167a88b7613eb2a91bd1253a818719509646a pending: gate red: none` (rc 3) on every poll, about 70 s apart, from 17:00:49 to 17:30:50 UTC (`ev/classify.log`). No red was printed. I stopped waiting after about 30 minutes, as the brief directs, and this verdict carries `pending-ci: gate`.
- At render time, `review_packet.py` refused with `introduced-red: unreadable` because `governance / instrument-self-tests` was in progress. That job is not in the owed-reds set (`ev/owed_reds.txt`).
- The packet's digest showed `budget-raise-gate / budget-raise-gate` failure. That check is red by design until an approving review lands at this head: the raise is the `tests/features_frozen_budgets.json` and `tests/structure_budgets.json` rows that `## Raise justification` lists. The body answers it under `## Red checks`.

## Findings

none
