Fix review: merge 1cf7c1bace89f04fc23e852344581f3f336e73a2
pending-ci: gate

Second review round, a delta review: the change since 95b3f25cce2d03d8950d61829a4cbf16334974bd, whose block was `class-open` on #4479.

## The block is resolved

The hand-listed `steady_key` is gone. The kept live half is keyed on `whatif.job_key`, a sha256 of the pickle of the very optimizer and inputs the live half is solved from. An input cannot be left out of the key without being left out of the solve. No class in a job drops state when pickled (the only `__reduce__` in the package is `EntryConfig`'s, which keeps every value), so the in-process fallback, which does not pickle, reads nothing the key misses.

An ask that changes nothing (power_cap_kw=1000) must read 0. `rv_key.py --sequential`, the instrument of the block, at both heads:

| what moved between two asks | 95b3f25c: held solves, figure | 1cf7c1ba: held solves, figure |
|---|---|---|
| nothing (null) | 1, -0.0 | 1, -0.0 |
| prices x1.5 | 1, **354.31** | 2, -0.0 |
| heat loss x1.3 | 1, **217.09** | 2, 0.0 |
| target +1 | 1, **0.01** | 2, 0.0 |
| humidity | 2, -0.0 | 2, -0.0 |
| room -1 | 2, 0.0 | 2, 0.0 |

Through the real refresh path (`rv_reach.py`, WIN=fetch): new prices read 124.94 at the old head and 0.0 here; unchanged prices read 0.0 at both, with the half still reused (1 held solve) here.

The finder's `race_steady_pair.py` (sha1 2cf1de9f, as the body names) reads -0.0 and a floor gap of 0.0000 in its race, sequential and no-writer arms, at both heads.

The block also asked for a test that pins the key's members. The census reads its rows from the classes' own fields, moves each one and moves it back: 350 asks. A field that moves without a re-solve fails it. Four inputs are declared as ones the live half does not read, and each is asserted to keep the half.

## Mutants

Ten targeted mutants of the repaired lines, each in its own copy of the tree, all killed by the PR's section; the unmutated control passes 13 of 13 (`ev/logs/mut_delta.log`). They are: key ignored, plan identity ignored, digest of the inputs alone, digest of the optimizer alone, keyless half kept, digest error let through, half never reused, quiet states empty, snapshot not passed, floors uncapped.

- The keyless-half mutant is on whatif.py:262, the line of the body's PROOF. I did not reproduce that PROOF line with `mutant_run.py`: I gave it my section-only driver, which is not a tracked file, and it printed VACUOUS under its attribution rule (`ev/logs/proof262.log`). That is a fault of my command, not a survivor.
- The hand-added ledger row, has_min_prices RETURN_DEL: `tests/typing_ruler.py` exits 0 unmutated and 1 mutated. The bot's ten rows were not re-driven.

## The merges

- `git show --remerge-diff` is empty for 1cf7c1bace, 2a3a32cb34, 3ceb9c9d31 and 49ca3c4c95: no line differs from the automatic merge. `tests/structure_budgets.json` was resolved by the ledger driver, and `tests/structure.py` passes on it with every changed row below main's: 16343, 7393, 21487.
- The PR's added and removed production lines are identical to those at 54a2b1c93e.
- The head merges with the current origin/main without a conflict (`ev/logs/merge-tree.log`).

## Other checks at this head

- `tests/features_plan.py`: ALL 377 passed, rc=0. `tests/entities.py`: ALL 3261 passed, rc=0.
- `env_drift.py --all` against the merge base d92805c868: no unclaimed drift and no stale fixture, 57 scenarios. `--claims-only origin/main`: ok. Both claim files, VERSION, the manifest and RELEASE_NOTES.md are untouched.
- `score.py --diff origin/main`: dS +5.6361 IMPROVES, as the body states. `class_ratchet.py` rc=0. `features_freeze.py --check`: HOLDS.
- Cost of the new key on the event loop: median 0.23 ms and 14 kB on this machine; 20 fresh equal builds give one key (`key_cost.py`).
- The body names 1cf7c1bace as its head.

## Findings

None.

## Not measured

- `tests/features.py`, `tests/features_model.py` and the mutation table were not run by me; the body's results for them are not re-derived.
- The PR still stood at 0a82d6fb54 when I read it, and this head had no check runs. The verdict rests on no CI result.
- `rv_key.py` with RVW=mode fails at both heads, because the harness assigns to a frozen field. The PR's census moves the two block flags and the optimizer-active flag instead.
- The six other fixes of the PR were reviewed at 95b3f25c and are not re-reviewed; their checks pass here.
- `rv_key.py`, `rv_reach.py`, `plan_slice.py`, `mut_delta.py` and `key_cost.py` are reviewers' instruments, not the finder's.
