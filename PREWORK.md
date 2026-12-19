STATUS: READY

# Pre-work for #4400 (D16-k3-2): a restore or release to an unavailable entity counted as landed

- Base SHA: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main at 2026-12-19T20:19Z, the merge base)
- Code head SHA (measured): `c729011b6136afb02d76e3aa0c26d7dc8e93bc9c`; this file is the one commit after it
- Branch: `prework/r12/4400`

## The defect, re-verified at the base

Home Assistant's entity services skip an unavailable entity (`inputs.delivers_to`).
`off_restore._land` counted any write that did not raise as landed and disarmed the key,
so a restore sent during a drop-out was lost. `pump_arbiter._write(release=True)`
answered True for a non-delivering entity, so `_release_row` reported the row done unsent.

## The fix

- `off_restore._land` now takes `hass` and the writer, not an already-built coroutine. Where
  the target is an entity (`Restorer.is_entity`, default True; a baseline entry with no
  restorer is always an entity) and `delivers_to(hass.states.get(entity_id))` is False, the
  write is not sent: the restore is a failure, latched by `log_held`, and the key stays armed
  for the next cycle (or the next setup after an unload).
- `Restorer.is_entity=False` marks the ECL110 MQTT topic restorer (`heat_curve._mqtt_restorer`),
  which has no state to read and still lands on the publish's own answer.
- `pump_arbiter._write`: a non-delivering entity returns `not release`. The step path skips it
  as before (True), a release still owes it (False), so `_release_row` stays armed.

Alternatives considered: (1) the perturbation's shape, wrapping `_land` with a check that
`close()`s the coroutine the caller already built: it sends nothing but builds a write only to
discard it, and keys the check on `"." in entity_id`, which a topic can contain; lost to taking
the writer and checking before building the call. (2) `homeassistant.core.valid_entity_id` to
tell a topic from an entity: the stub carries no such symbol (fixer.md step 13) and an explicit
field on the restorer says the property directly; lost.

## Harness before/after

Harness: `restore_matrix.py` from `refs/heads/r12pre/find/D16-k3` (`harnesses/m6/restore_matrix.py`,
sha1 `1cda1aa17637acc944e63ec52a28b132363fdcf1`), copied to
`dev/audit/rounds/round12/D16/k3/m6/` (kept out of the tree, as fixer.md step 3 says).

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m6/restore_matrix.py --arm <arm> [--perturb|--null]

| arm | base 346ae68d | base --perturb | base --null | head c729011b | head --null |
|---|---|---|---|---|---|
| unavailable_letgo: lost | 3 (switch.hp, number.freq, number.valve) | 0 | 0 | 0 | 0 |
| unavailable_unload: freq after Off (baseline 70) | 45 Hz | 70 Hz | 70 Hz | 70 Hz | 70 Hz |
| unavailable_unload: armed after unload | 0 | 3 | 0 | 3 | 0 |

The head reads exactly the perturbed figures. Thread factor 1.000 on every run.
The harness's other two arms measure other findings and read the same at both ends (the
fix leaves them alone): `heatcurve_letgo` heatcurve_unrestored=3 at base and head;
`disinfection_off` disinfection_off_writes=2 at base and head.

## Failing test first

`tests/features_actuation.py`, the span after R11-OUTSIDE-WOOD-MASONRY-HEATER (D16-k3-2), drives
the production `off_restore.async_arm`/`async_restore`, the real `heat_curve.MQTT_CONSUMER`
and `pump_arbiter._write`:

- at the base (commit `40b17e6f87`, test only): `2 of 209 FEATURE CHECKS (ACTUATION SEAM) FAILED`.
  The entity arm read `first=2` (both counted landed while unavailable), and the release read
  `{'unavailable': (True, True)}`. The topic control passed at the base too.
- at the head: `ALL 209 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

Null controls inside the test: the same restore with the targets available lands both keys at
once (2, nothing armed). The release with the entity available lands (True). The step path to an
unavailable entity stays True, as before.

## PROOF lines

`mutant_run.py --probe --diff 346ae68d...HEAD --mutant '<m>' --cmd 'python3 tests/features_actuation.py'`
(`PYTHONPATH=tests/hastub` exported):

    PROOF custom_components/heatpump_optimizer/heat_curve.py:189 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/off_restore.py:354 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/off_restore.py:121 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/off_restore.py:355 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1637 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1638 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

These were taken at `d825bb1d96`. The two later commits change a docstring and add
`err: Any` above the guard, so the off_restore line numbers move by about one. The round-12
fixer re-takes them at the PR head.

## Seam enumeration (fixer.md step 8)

The issue's rule, `grep -n 'off_restore.Restorer(\|register_release' custom_components/heatpump_optimizer/*.py`,
at the head returns 7 `Restorer(` sites and 1 `register_release(` call:

| seam | target | disposition |
|---|---|---|
| circulation.py:79 pump (neutral) | entity | closed: `_land` gate |
| heat_curve.py:129 curve (baseline) | entity | closed: `_land` gate |
| heat_curve.py:132 curve (neutral) | entity | closed: `_land` gate |
| heat_curve.py:189 ECL110 topic (neutral) | MQTT topic | `is_entity=False`, lands on the publish's answer (tested) |
| number_restore.py:34 frequency / valve (baseline) | entity | closed: `_land` gate |
| pump_arbiter.py:2362 supply (neutral) | entity | closed: `_land` gate |
| pump_arbiter.py:2379 space set-point (baseline) | entity | closed: `_land` gate |
| pump_arbiter.py:2399 `register_release(ROW, _release_row)` | entities | closed: `_write(release=True)` gate |

Every `Restorer` restore goes through `_land` (both callers, `_restore_baseline` and
`_restore_key`). A baseline entry whose consumer is gone (`_WRITERS`, restorer None) is gated
as an entity.

D12 matrix over the axes this diff reaches: target state (available / unavailable / no state)
× restorer kind (baseline entity / neutral entity / topic / release). Tested rows:
- baseline and neutral, unavailable then back;
- baseline and neutral, available;
- topic;
- release, unavailable and available;
- step write, unavailable.

An entity with no state object takes the same branch as unavailable (`delivers_to(None)` is
False), which three `tests/features.py` fixtures exercised. Behaviour change for an install:
an entity removed from Home Assistant while its restore is still armed stays armed. The failure
is warned once (latched) until the entity returns or the consumer is unconfigured. Before, the
key was disarmed with nothing delivered.

## Tests run (head unless stated)

- Scoped gate, `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68d ./tests/run.sh`
  at `706d5d0e42`: `MODE: SCOPED -- 32 script(s) run, 11 scoped out`. 3 scripts were red, each repaired since and
  re-run alone:
  - `tests/features.py`: 9 checks red. Three fixtures armed restores to stand-in entities with
    no state (`number.space_setpoint`/`number.flaky` via `_ghc_coord`; `number.a`/`number.b` in
    `_r11ar_unit`; `number.slow` in `_r11ar_twice_scn`). Each now plants a state, in place:
    no line added, `features_freeze.py --check` HOLDS. Re-run: `ALL 6488 FEATURE CHECKS
    PASSED` at 706d5d0e and again at c729011b (RC=0).
  - `tests/doc_claims.py`: the comment ratchet (a `_land` docstring sentence over 40 words);
    split. Re-run at c729011b: `ALL 476 checks PASSED`.
  - `tests/typing_ruler.py`: mypy `assignment` +1 on `err` in `_land`; typed once. Re-run:
    `ALL 9 typing-ruler checks PASSED`, `errors did not grow`.
  - Every other scoped script was ok, including `env_drift.py --all` (golden drift, 314 s),
    `entities.py`, `golden.py`, `card.mjs`, `card_drift.mjs` and `arch_score_head.py`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`. The first fix read
  `module_excess_loc 21494 > 21492 (+2)` (pump_arbiter.py is over MODULE_LOC_LIMIT). That was
  paid in the same module: the `_write` docstring addition became an inline comment on the new
  return. No budget file was touched.
- `tests/features_actuation.py`: `ALL 209 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- `tests/comment_ratchet.py`: OK. `features_freeze.py --check`: HOLDS (0 refusals).

## Architecture score

`python3 tools/audit/archscore/score.py --diff 346ae68d HEAD`:
`Architecture score: dS -0.0011 WORSENS (inadmissible: coord_footprint 2518->2520)`.
The +2 is the new guard in `pump_arbiter._write`, a function handed the coordinator: one `if`
and one `return not release`, the new outcome a release needs.

Payments considered:
- Folding it into the existing guard: that needs `delivers_to(state)` or the other conditions
  repeated in the return expression, which is worse code.
- Checking delivery in `_release_row` before `_command`: also coord-handed, and it needs a
  per-slot entity lookup, so the count grows more.
- Inlining `_write`'s single-use `domain` local: a statement count moved without improving the
  code, which fixer.md step 17 refuses.

None was taken. The PR body owes the line the gate reads (`gate.py`), under
`## Architecture score`:
`` - `coord_footprint` 2518 -> 2520: a release to an entity Home Assistant will not deliver to is a new outcome (still owed) that _write must branch on; folding it into the existing guard duplicates its conditions ``.
This is no `*_budgets.json` raise. The fix reviewer judges the reason.

## What the round-12 fixer must still do to open the PR

1. Drop this `PREWORK.md` commit. It is unclassified on purpose, and it forces FULL
   (`tests/entities.py`). The code head is `c729011b`.
2. `git merge-tree --write-tree origin/main HEAD`: merge `origin/main` only on a conflict. Then
   re-execute steps 2-8 at the new head. Re-take the PROOF lines at the PR head's line numbers.
3. Run `tools/pr/prepr.sh` with `PREPR_SKIP_CLOSURES=1` on the committed tree and answer what it
   prints. This seat did not run it: its steps reach GitHub.
4. Write the body from the template: `Closes #4400`, `## Figures` from the tables above stamped
   with the PR head and `date -u`, the `## Architecture score` line, and the harness sha1
   citation. Note the behaviour change for an entity with no state.
5. Hand off through `seat/body_push.sh` and `handoff_push.sh` (author `hpo-author`, decision 0011).
6. Root cause (`defect-root-cause.md`): `tests/hastub`'s `FakeServices.async_call` delivers to an
   unavailable entity, which upstream does not do (the finder's harness models the drop). That
   is why no existing test saw this. Whether the stub should model it (fixer.md step 13) is for
   the root-cause seat. This seat did not change the stub.
