R12-HARN-D15-REPLAY: three corrections the D15 catch-up seats read.

- `d15_restart_gaps.py` prints the release a gap leaves (`release=`): the newest `vX.Y.Z` tag dated before it. `D15.md` step 1 reads it there. It named the newest tag of any kind, and origin's `archive/` tags include some dated between two releases.
- `dbg_bundle_gen.py` names each row's release and logs the lifecycle through the collector's own `mark`. `--restart ISO[=VERSION]` plants a cold restart.
- `debug_replay.py` seeds a cut window from the newest snapshot in the bundle's own ring taken at or before its start. Without one it says by how many seconds the seed is later and prints `smoke_verdict=void`, which `D15.md` step 5 says is no finding. An uncut replay keeps its seed and its verdict, and prints how late the seed is.

- `tests/entities.py` now runs the restart reader, so it joins `INERT_EXCEPT` and the closures that read it. `scopes.json` moves `tools/release/**` between two D5 seats, byte-identical to 69b4891c, on the coordinator's instruction, because this diff left D5 s2 at 4502 of 4500 units.

Answers to the block on 56c597df98521458ac1e742a34520c424b2a2d92:

- `cut-start-only` and `cut-end-only`: `_seed_checks` now drives `--start` alone and `--end` alone, each `void` with no snapshot before the window and seeded from one that precedes it. Each mutant fails its own new check and nothing else.
- The merge with R12-EVAL-REGRET-INSTALLS: the generator's stand-in coordinator is a small class, `_StandIn`, with `hass` and the harness's `FakeEntry`. A `SimpleNamespace` cannot be a weak key, so `debugger.collector_for` refused it.

For the reviewer to judge: an uncut replay is also seeded from the end of the bundle, and its verdict still counts, because the roster says the full-length window must not change. The `SEED LATER` line states it.

## Head

5bb746c105f3d1a7770afbec8c7f47bd3dc07b58, measured on merge base 7e94959af0a127d22db05755fe12af788637afbf.

## Approval

Pending: `@tvofi`'s approving review before the merge; `dev/governance/dimensions/D15.md` is policy. No budget cap is raised.

## Mutation proof

`<check>` runs `gate_checks()` of the module named; the checks and the edited lines are in one file.

- `PROOF tools/replay/dbg_bundle_gen.py:250 LINE_REVERT: killed by tools/replay/dbg_bundle_gen.py, which the diff changed; green on the head and on an inert edit` (the empty `lifecycle` restored).
- `PROOF tools/replay/dbg_bundle_gen.py:447 LINE_REVERT: killed by tools/replay/dbg_bundle_gen.py, which the diff changed; green on the head and on an inert edit` (`--restart` not passed on).
- `PROOF tools/replay/debug_replay.py:527 LINE_REVERT: killed by tools/replay/debug_replay.py, which the diff changed; green on the head and on an inert edit`.
- By hand on the `cut=` expression in `main()`, which the tool does not draw, run against this head's checks and against 56c597df's:

| mutant | checks failed at 56c597df | checks failed at this head |
|---|---|---|
| `cut=last < held[1]` (start half deleted) | 0 | 1, "a window cut by --start alone" |
| `cut=first > held[0]` (end half deleted) | 0 | 1, "a window cut by --end alone" |
| `first >= held[0]` | 1 | 1, "the uncut replay keeps" |
| `last <= held[1]` | 1 | 1, "the uncut replay keeps" |
| the halves parenthesised (inert control) | 0 | 0 |

- By hand on `d15_restart_gaps.py`, unchanged since 56c597df, each killed by "the restart reader dates a gap by the newest vX.Y.Z tag before it": the filter removed, the filter matching anywhere in the name, the oldest tag taken, the date bound removed.
- Every mutant the tool draws was run. 27 survive: 26 sit inside the check functions (a fixture value moved to one the check reads the same, a stand-in's return or clock reset, one `<=` between sets made `<`), and one deletes `LifecycleLog.__init__`'s `self._coordinator = None`, which `cycle` assigns before any read. None is in the replayed or generating code otherwise.

## Null control

- Restarts: the two-day bundle prints `restarts_logged=0` before and after. Its rows equal the merge base's apart from `version` and the solve times, and its stores are equal.
- Tags: with no release before the gap, `release=unknown`.
- Seed: the uncut replay of one bundle gives the same counts and offender lines at both ends; only the seed lines are added.

## Figures

- `python3 dev/audit/harnesses/d15_restart_gaps.py --bundle B --plant 12054 --repo R`, taken at 56c597df, the file unchanged since: `release=v11.0.6`, where R is a clone with an `archive/planted` and a `v99.0.0-beta.1` tag dated after v11.0.6 and before the gap. The old command's newest tag there is `archive/planted`.
- `python3 tools/replay/dbg_bundle_gen.py --days 2 --out D`: at the merge base 96 rows, none with a `version`, and `lifecycle` empty. At the head all 96 carry one, and `lifecycle` holds one `start`.
- `python3 tools/replay/dbg_bundle_gen.py --days 1 --restart 2026-01-15T12:00:00+01:00=9.9.9 --out D`, then `python3 dev/audit/harnesses/d15_restart_gaps.py --bundle D/bundle.json`: one `RESTART`, `version=9.9.9`; 24 rows on the old release and 25 on the new.
- On the two-day bundle at the head, `python3 tools/replay/debug_replay.py --bundle D/bundle.json` with:
  - `--start 2026-01-16T18:00:00+01:00`: 12 cycles, `seed_minus_start_s=19800`, `smoke_verdict=void`. With the start half deleted the same command prints `smoke_verdict=pass`.
  - `--end 2026-01-15T03:00:00+01:00`: 6 cycles, `seed_minus_start_s=171000`, `smoke_verdict=void`.
  - `--start 2026-01-16T00:00:00+01:00 --end 2026-01-16T06:00:00+01:00`: 12 cycles, `seed_minus_start_s=84600`, `smoke_verdict=void`.
  - no window: 96 cycles, `agreement=26`, `seed_minus_start_s=171000`, `smoke_verdict=pass`.
- Withdrawn from the earlier body: the 47 and 48 accuracy-sample counts, which no committed harness re-derives.
- Trial merge of eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7 (`handoff/r12-merge-regret-installs`), its one conflict resolved as under Forward-carry, then `dbg_bundle_gen.gate_checks()`: 0 of 12 fail from this head; from 56c597df it raises `TypeError: cannot create weak reference to 'types.SimpleNamespace' object`. `debug_replay.gate_checks()` fails 0 on both.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir D`: `MODE: FULL`, because the diff edits `tests/closure.py`. The three scripts the diff reaches without that edit were run with `PYTHONPATH=tests/hastub`; the rest is CI's:
  - `python3 tests/class_ratchet.py`: `RESULT classes=23 controls_run=20 void=2 failed=0`
  - `python3 tests/doc_claims.py`: `ALL 478 checks PASSED`
  - `python3 tests/entities.py`: `ALL 3304 ENTITY CHECKS PASSED`
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED`.
- `python3 tools/pr/ci_predict.py`: no red predicted.
- `python3 tests/env_drift.py --all 7e94959af0a127d22db05755fe12af788637afbf`: `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `node tools/policy/policy_lint.mjs --budgets`: `dev/governance/dimensions/D15.md` 38 lines and 826 tokens, caps 40 and 832. No cap is raised.

## Unpinned sites

none beyond the equivalent mutant named under Mutation proof.

## Red checks

none

## Forward-carry

- R12-EVAL-REGRET-INSTALLS merges first by the plan, and is not on main at this head. `D15.md` merges cleanly with its head eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7. `tools/replay/dbg_bundle_gen.py` conflicts in one place, the adjacent `issued_forecasts` and `lifecycle` keys of the returned bundle: keep both, `lifecycle` as `log.rows`. No other edit is needed. Carry: dismissed: the merge of main into this head resolves it

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
