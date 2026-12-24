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

`a9e1556fd8cd432f30b15adb318161e84975aa6d` is `b04ff824` with #4909's `30cde02f` (one comment split) merged in by the repository's merge drivers, with no hand resolution.

`b04ff8248239a9518499bdd3a2d4de023b897b40` is `4967fe19` with #4909's fix `ab8f1d38` merged in by the repository's merge drivers, with no hand resolution.

`4967fe1930ff8d98b7546adacf841cf9e53f9e38` is `5bb746c105` with `c93e0369` merged in: one hand resolution in `tools/replay/dbg_bundle_gen.py`, both keys kept and `lifecycle` as `log.rows`. It contains `c93e0369`, so it lands after or together with R12-EVAL-regret-installs; where the Forward-carry line below names `eabe16b4`, the head merged is `c93e0369`. It changes `dev/governance/dimensions/D15.md`, so it needs the code owner's approving review.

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

- `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/d15_restart_gaps.py --bundle B --plant 12054 --repo R`, taken at 56c597df, the file unchanged since: `release=v11.0.6`, where R is a clone with an `archive/planted` and a `v99.0.0-beta.1` tag dated after v11.0.6 and before the gap. The old command's newest tag there is `archive/planted`.
- `python3 tools/replay/dbg_bundle_gen.py --days 2 --out D`: at the merge base 96 rows, none with a `version`, and `lifecycle` empty. At the head all 96 carry one, and `lifecycle` holds one `start`.
- `python3 tools/replay/dbg_bundle_gen.py --days 1 --restart 2026-01-15T12:00:00+01:00=9.9.9 --out D`, then `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/d15_restart_gaps.py --bundle D/bundle.json`: one `RESTART`, `version=9.9.9`; 24 rows on the old release and 25 on the new.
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

Carried in from #4909's commits (`c93e0369`), which this head contains; the sites and answers are #4909's own:

- `custom_components/heatpump_optimizer/coordinator.py:1665 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1709 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6278 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6278 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:7080 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:737 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:837 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/debugger.py:851 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:21 CONST`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:66 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:70 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:72 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:76 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:78 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:82 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:84 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:89 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:91 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:93 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:97 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:99 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:104 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:110 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:112 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:119 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:121 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:125 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:131 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:138 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:141 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:143 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:145 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:148 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:153 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:157 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:160 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:171 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:194 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:195 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:198 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:201 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:216 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:239 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:242 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:248 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:249 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:254 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:256 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:259 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:260 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:266 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:270 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:274 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:276 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:283 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 BOOLOP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:286 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:288 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:293 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:294 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:297 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:298 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:301 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:310 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 CMP_BOUND*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:312 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:316 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:334 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:343 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:353 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:359 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:362 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:385 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:387 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 CMP_BOUND`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issued_forecasts.py:390 RETURN_DEL`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:539 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:543 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:545 CLAMP_DROP*2`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:547 GUARD_OFF`: killed by `tests/debug_collect.py`; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:548 CLAMP_DROP`: killed by `tests/debug_collect.py`; pinned by mutation-autofix

## Red checks

Carried in from #4879's commits, which this head contains; the answers are #4879's own:

Carried in from #4880's commits, which this head contains; the answers are #4880's own:

Carried in from #4845's commits, which this head contains; the answers are #4845's own:

Carried in from #4855's commits, which this head contains; the answers are #4855's own:

Carried in from #4907's commits, which this head contains; the answers are #4907's own:

Carried in from #4843's commits, which this head contains; the answers are #4843's own:

- `governance / wave-script` at `c0d43e053a` (job 159140921162): `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904
  repaired it. This head holds #4904, and the same check is green on main `7e94959a` (job 159154055304). The cheaper detector is the script itself, run locally.
- `gate` at `c0d43e053a` (job 159146400444): it aggregates that red and runs that were cancelled before a verdict, `governance / env-matrix` among them.
- `check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): refused this diff merged with main `7e94959a`; repaired as described under `## Head`. That command is
  the cheaper detector; it exists.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
Repair round 1: `tests/entities.py` caught `archscore.shared_inplace_writes` above its `ci_budgets.json` row on a draft of this repair, before any push. The seeding became a method of the class that owns the fields. No CI run exists at the new head.

- `tests / typing`: red on a commit of the batch below this head, not on this group's. Of the 11 commits in `origin/main..3a00e18d32`, the check ran on three and none failed: `3a00e18d32` and `8f4b36f271` success, `74a9878f59` cancelled. `tests/typing_ruler.py` exits 0 at `6acc8043fc`. The cheaper detector is that script, 23 s here, already in the scoped gate.

- `governance / policy-docs` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / closures` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: `tests/class_ratchet.py` read N-stale-step-actuation 31 above its record of 30 before this merge. The cause was the enumerator, fixed by #4873, which this head now holds: the script exits 0 here with every count at its record.
- Repaired here, both red at `8f4b36f271` (run 51210915602) and green at main `c2f41ca8ac`:
  - `tests / fast (3.14, 2/4)`: `tests/entities.py` had 3 failures because `ComfortLearner.observe_quiet_period` was not in the N-confounded-learner census. It is registered as guarded.
  - `tests / fast (3.14, 3/4)`: N-silent-zero read 53 above 52. A setpoint override refused by a freeze now logs the reason instead of returning silently.
  - `tests / mutation`: 26 unpinned sites. All 26 are pinned here by `tests/mutation_table.py --pin-killed`, 0 left.
- Cheaper detector: `tests/class_ratchet.py` takes under a minute, and the fixer's scoped gate already names it. The first handoff did not list it.

- `pr-contract / pr-contract`: red at `1959104b71` (job 159182258617, a commit of #4859 that this head holds) because the body then did not name `governance / wave-script`; no code check. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body` with the red list, which answers in seconds.


`tests / class_ratchet`: red at `a1f7a189d9` on `P11` and `N-swallowed-failure`, repaired here. Main holds #4874's enumerator, and against it this head reads `P11` 19 against 19 and `N-swallowed-failure` 54 against 54. `python3 tools/audit/classes/ratchet.py --class <id>` is the cheaper detector, it exists, and it answers in under a minute.

`tests / product_reads`: `--self-test` red at `a1f7a189d9` for the two modules missing from `HOLD_MODULES`, repaired here; that self-test is the cheaper detector, it exists, and it answers in seconds.

`tests / briefs`: `policy_lint.mjs --pr-body` finds it red on an earlier commit of the pull request's history, from the batch once merged into it. At this head `node tools/policy/brief_lint.mjs` reads 0 errors across 46 files; that linter is the cheaper detector, it exists, and it answers in minutes.

`tests / typing`: read red the same way, on an earlier commit of that history. At this head `python3 tests/typing_ruler.py` passes; it is the cheaper detector, it exists, and it answers in minutes.

The earlier rounds' reds, each at the head it names; the `tests / mutation` entry's sites are now pinned:

`gate`: red at `28028f372e` because the runs beside it were still being judged, which is all its log names; `tests / mutation` and `tests / closures` below are the reds it waits on. The stand-in run of the scoped suite at that commit was red on `tests/stress.py` and `tests/harness_headers.py`, both CPU-cost bounds; the second passed alone. No cheaper detector exists for a cost bound than the run that measures it.

`tests / closures`: `UNDER-SCOPED` at `28028f372e` for `tests/features_actuation.py` (4 files), `tests/features_cycle.py` (1) and `tests/features_model.py` (1). `closures-autofix` repaired it there; the rebuild records the same entries again with the tool, and `python3 tools/pr/ci_predict.py --base origin/main` predicts no red. The cheaper detector exists: `./tests/derive_closures.sh --single <script>` on each touched script.

The stress sweep (`tests/stress.py`): 68.90x in the gate and 76.60x alone against the 68.54x budget at `28028f372e`, on a shared cloud box (the stand-in run's record, on ref `probe/rev-4854-10589410`). Its recorded closure in `tests/closures.json` holds one file of this diff, `pump_mode.py`, whose change replaces a failed write's log call with `log_held`; no solver file is touched. The control, on ref `probe/r12-stress-main` (`fcfc63be6d`), one pass per tree on one four-core cloud box: main at this branch's merge base `c2f41ca8ac` reads 70.00x, main at `a1e6856484` 72.11x, `28028f372e` 70.97x, each over the budget. The head reads inside main's own range, so the red is the box's; the record itself says one pass is not a stable verdict. At this head, one pass on a four-core cloud box against main `d46b45d398`, is green: 136 of 136 checks, the whole-solve CPU median 1.109x of the baseline beside it.

`tests / mutation`: red before the review repair on sites with no ledger row; each now has one, and none is unpinned at this head. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

`check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): red on the earlier rebuild once merged with main, D5 seat `s2` over 4500 units; repaired by the seat move under `### What changes`. That command is the cheaper detector, it exists, and it answers in seconds.


- `arch-score / arch-score`: red at `b1ba6677b1` (job 159226021949) because the body had no line for `coord_footprint`; answered under `## Architecture score`, no code change. The cheaper detector exists: `python3 tools/audit/archscore/score.py --diff <merge base>` before the push names the metric, and it answers in minutes.

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- `tests/class_ratchet.py`: was red at `885689e75a`, `N-stale-step-actuation` 27 above its recorded 26. Main reads 25 and #4855 alone 26; the two seams the merge of #4855 with #4872 added were `_grid_view` and `_freq_view`. Neither writes to a device: the enumerator joins an undecided call by its bare name, and its path from `InputReader.read` ran through `whatif.steady_pair`'s callback parameter `build` to the optimizer's `build`. `b4f2483208` renames that parameter `make_job`; the class reads 26, both views reach no write, and every caller passes it by position. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/n_stale_step_actuation.py` on the merge of the two.
- `tests / closures` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: red on the class ratchet, `N-stale-step-actuation` seams=31 above 30 (#3764); the row `tests/class_ratchet.py` below answers it.
- `gate`: the aggregate. Job 158275950279 at `81019ef910` failed because run(s) 51231848083 and 51239601440 at that head were still being judged and their gate decides; its log names no failed lane. It has no cause of its own and no cheaper detector.
- `tests/class_ratchet.py`: was red at `2479d9c289`, `N-stale-step-actuation` 31 against its recorded 30 (#3764). The added row was `_freq_view`, which publishes a dict and writes to no device; the old enumerator joined calls by bare name. #4873 is now on main and resolves the receiver: at `638142e321df70fcb00cc6abe9baf4b22d3987e2` the class reads 26 at its recorded 26, and `python3 tests/class_ratchet.py` ends `failed=0`. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/ratchet.py --class N-stale-step-actuation` before the handoff.
- `tests / typing` (job `158180632437`, at `d78ba59519`): red on a commit of #4842 that the batch tree carries, one mypy error above the recorded 0. It is not this group's: the lane's pinned mypy passes on the base and on this head (`python tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED` at both). No cheaper detector is owed here.
- `tests / mutation`: was red on the 21 unpinned sites, which are now pinned in this diff. Cheaper detector: `tools/pr/ci_predict.py --only mutation`.
- `tests/stress.py`, `tests/harness_headers.py`: not run locally; both need the machine to themselves and are left to CI.


- `governance / wave-script` at `81a35b0c` and, below #4843, `1959104b` and `c0d43e05`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `81a35b0c`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4859, #4907, #4855): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / mutation` and `tests / mutation-autofix` at `ad1ea5dc9a`: the unpinned sites of finding 1, repaired here. The cheaper detector exists: `tools/pr/ci_predict.py` lists added unpinned sites before a handoff, and it lists none now.
- `tests / fast (3.14, 4/4)` at `ad1ea5dc9a`: `tests/class_ratchet.py`, N-swallowed-failure 56 over 54, inherited from main. Main repaired it in `0c3dbf01`, which this head contains; the script passes here. The same script runs locally before a handoff.
- `tests / closures` at `ad1ea5dc9a`: cancelled, no failing script named. No cheaper detector: the limit is the runner's.
- `gate` at `ad1ea5dc9a`: the aggregate of the above. It has no cause of its own.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: on `main` in `tests/entities.py`, on a line this pull request does not change. The template is rendered in a test and compared as text. No cheaper detector: the alert is CodeQL's own.


- `governance / wave-script` at `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `c70ca3d1`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.


- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / fast (3.14, 3/4)` at the reviewed head: `tests/doc_claims.py` #4476, the untyped `entry`. Repaired; the script is green here.
  Cheaper detector: that script itself, 210 s, which the scoped gate selects for this diff.
- `gate` at the reviewed head: the run that holds that shard aggregates it; the edit-triggered run names no defect, as the review read it.
- `tests / closures` at e3bcf5b88e: `COPY-CLAIMED`, `ISSUES` in `tests/validate.py`. Repaired by the rename. Cheaper detector: `closure.py no-copies`, about 12 s;
  `prepr.sh` runs it, and `PREPR_SKIP_CODE=1`, which this branch's handoffs set, skips it.
- `tests / mutation` at e3bcf5b88e: `ADDED UNPINNED` on the three guards above. Repaired: all three are pinned. Cheaper detector: `prepr.sh`'s
  unpinned-sites step, which had named them.
- `pr-contract` at e3bcf5b88e: the body did not name `tests / closures` under this heading. Repaired by the line above; the check re-reads the body when it is updated.
- `gate` at e3bcf5b88e: aggregates the reds above.

At this head, everything below it included, against origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`, 2026-12-24, each rc=0: `tests/structure.py` (`class_excess_loc` 16174 (main 16227), `max_class_loc` 7312 (main 7380), `module_excess_loc` 21313 (main 21371)), `tests/closure.py no-copies`, `tests/env_drift.py --claims-only b669484a` and the D5 and D6 unit count (D5 `s2` 4160 of 4500). No other suite was run here after the merge; the rest is left to a cloud run and to CI.

At `ab09cd6f`: `tests/validate.py`, `entities.py`, `doc_claims.py` and `class_ratchet.py`, the scripts the delta since 404749e2ca selects, exit 0,
and so do `structure.py`, `guard_pins.py` and `closure.py no-copies`. The rest of the scoped gate is CI's.

Local: `GATE_SCOPE=auto GOLDEN_MODE=drift` run of `tests/run.sh` on the parent commit, 43 scripts passed, 2 scoped out, `stress.py`,
`harness_headers.py` and `env_drift.py --all` included. 
At the merged head 404749e2ca0d70acabccba9cf092b76d96aae6a4, against 9e8d9ab5f8: `tests/features_surface.py`, `entities.py`, `doc_claims.py`, `class_ratchet.py`, `structure.py`,
`typing_ruler.py`, `guard_pins.py`, `features.py`, `features_plan.py`, `features_inputs.py` and `config_flow_steps.py` exit 0, and so does
`env_drift.py origin/main --all`. `plan_breach_matrix.py` reads 80 cells, 0 bad, 56 with a notice, 30 mode cells, 0 bad; with `--drop`, 56 bad.
The other scripts the scoped gate selects were not run at this head; CI runs them.
At the previous merged head 21b15ccd13238630bd97901d2f10990994ae23ca: the 41 scripts the scoped gate selects against 5edddfc24f were run; 40 pass and `tests/harness_headers.py` has one red (next lines),
some of them by `tests/run.sh` in drift mode and the rest directly, `tests/golden.py` through `env_drift.py --all`; `tests/stress.py` and
`tests/harness_headers.py` ran alone. `plan_breach_matrix.py` reads 80 cells, 0 bad, 56 with a notice, 30 mode cells, 0 bad, and 56 bad with `--drop`.
`tests/harness_headers.py`: 111 of 112, twice; `sysid_estimator_frontier.py` reads 264 s and 261 s of CPU against its 240 s headroom, while one run
of the script on plain main passed. The harness costs what the box's load makes it cost: two copies of each tree run at the same moment read 269 and 273 s
at this head and 286 and 288 s on main, and run alone 189 s here and 216 s on main, with the same RESULT values. It imports `sysid.py`, `thermal_model.py`
and `presets.py`, which this diff does not touch. CI's own run of the script decides.
The proofs under `## Mutation proof` were not re-taken: the lines they name are unchanged, and their numbers are those of the head they ran at.


none

## Forward-carry

- R12-EVAL-REGRET-INSTALLS merges first by the plan, and is not on main at this head. `D15.md` merges cleanly with its head eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7. `tools/replay/dbg_bundle_gen.py` conflicts in one place, the adjacent `issued_forecasts` and `lifecycle` keys of the returned bundle: keep both, `lifecycle` as `log.rows`. No other edit is needed. Carry: dismissed: the merge of main into this head resolves it

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
