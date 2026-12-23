A plan that must break the comfort floor now says so. With the fuse guard on, a cold day and a heavy house load,
the live plan fell up to 5.5 °C under the floor and no entity, notice or event said it (finding D6-s6-01, high),
although the option's own help text promises that it does. The solve already computed the figure; only the what-if read it.

**What is published**

- The space and hot-water plan sensors carry `floor_breach_c` (the worst planned shortfall) and `floor_breach_causes`,
  only while a limit is in force on that channel.
- One repair notice per config entry and channel above 0.5 K, cleared when the plan recovers or the entry unloads,
  in all six languages. Its text names the limit when exactly one is known: the fuse, silent hours, measured capacity,
  a quiet Off window or the pump's mode. For none or several it names none and points at the sensor's list.
- A limit is named only when it held the pump back while the temperature was under the floor, up to the worst step.

**Shape**

- `plan_breach.py` (new, no Home Assistant import) is the one reader of the figures, and owns the 0.5 K threshold and
  the cause. The sensors and `issues.note_plan_breaches` both read it. The optimizer still computes the figures.
- The hot-water figure was published only under a mode block. A cap or an Off window leaves the same cold tank, so it is
  now published for those too, once one of them is known to be behind it. This is the sibling of the reported defect.
- `features_plan.py`'s P1 check said a partial cap leaves "no tank-floor breach". It passed because the key could not
  exist there: the tank in that cell ends 7.087 K short. The check now asserts that figure.

**Alternatives that lost**: reading `predictive_info` in the sensor and again in the notice (two thresholds, two
readings); one notice for both channels (the remedies and the recovery differ).

## Head

`b2742c4e1bfab8733109be32ffc2100cb51d2d20` merges origin/main `e24da1b7f0` into the authored head `f1ce8ac00cf9982568f74a6c357356bdf1a58640`, because that head did not merge into main without the repository's merge drivers. The drivers resolved every conflict; no code file was resolved by hand. The figures below were taken at the authored head.

f1ce8ac00cf9982568f74a6c357356bdf1a58640 (merge base d61fb33c08b266c1ac2491076769d8ee5d32e895; origin/main 733cc7fc7f at 2026-12-23T10:18Z).
It merges clean onto main and onto the heads of #4851 (c541b389b3) and #4860 (3b9ca3e490) by `git merge-tree --write-tree`.
The brief has this merge after both.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/optimizer.py:4999 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:2280 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

Both taken at the head. The new cycle checks run against the merge base's package: 7 of 8 red, the eighth is the guard-off
null control.

## Unpinned sites

- None left: `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_surface.py` pinned 23 of 23, and the one guard edited since was pinned again.
- `plan_breach.py` lines 45 and 46, STMT_DEL, survive `mutant_run.py` only: the two field annotations of the `FloorBreach`
  TypedDict. They have no run-time effect; `tests/typing_ruler.py` reads them.

## Null control

- Guard off: no attribute, no notice. Guard on with every floor held: the attribute reads 0.0, no notice.
- A recovered solve clears the notice. A second entry, held or unloaded, leaves the first one's notice alone.
- Goldens: 57 scenarios, no drift against the merge base, the capped `fuse_guard` and `capacity_curve` included.

## Combination matrix (D12)

One whole coordinator cycle per cell at -15 °C; a 16 A x 3 fuse with the house at 10.9 kW; Off window 07:00-23:00.
Figures are K under the floor, modulating / on-off compressor. Each figure over 0.5 has its notice, and each names the
column's own limit. "-" is no attribute and no notice.

| zones, valve, hot water | no limit | fuse: room | fuse: tank | mode blocks room | mode blocks tank | Off: room | Off: tank |
|---|---|---|---|---|---|---|---|
| one, none, off | - | 5.5 / 5.76 | - | 5.76 / 5.76 | - | 3.66 / 3.66 | - |
| one, none, on | - | 5.5 / 5.76 | 21.27 / 21.27 | 5.76 / 5.76 | 21.27 / 21.27 | 3.8 / 3.8 | 19.36 / 19.35 |
| one, throttling, off | - | 4.79 / 5.03 | - | 5.03 / 5.03 | - | 3.16 / 3.16 | - |
| one, throttling, on | - | 4.79 / 5.03 | 21.27 / 21.27 | 5.03 / 5.03 | 21.27 / 21.27 | 3.3 / 3.29 | 19.36 / 19.35 |
| two, none, off | - | 6.96 / 7.28 | - | 7.28 / 7.28 | - | 5.3 / 5.3 | - |
| two, none, on | - | 6.96 / 7.28 | 21.27 / 21.27 | 7.28 / 7.28 | 21.27 / 21.27 | 5.43 / 5.43 | 19.36 / 19.35 |
| two, throttling, off | - | 5.82 / 6.31 | - | 6.31 / 6.31 | - | 4.31 / 4.31 | - |
| two, throttling, on | - | 5.82 / 6.31 | 21.27 / 21.27 | 6.31 / 6.31 | 21.27 / 21.27 | 4.44 / 4.43 | 19.36 / 19.35 |

Not run: every slab-shunt cell. `const.TOPOLOGY_SLAB_SHUNT` is recorded as unmodelled and cannot be selected.
Tests in the suite cover one cell per limit and channel, and the on/off compressor under the fuse; the rest is the harness.
The first matrix run caught a defect in this fix (a fuse on an on/off compressor was named as an Off window); fixed and pinned.

## Figures

- Breaching cells that a surface names, 0 of 4 at the base and 4 of 4 at the head: `v_fuse.py` (sha1 dc5e6dff39) from `handoff/audit-r12-verify-d6-late`.
- Entities that move with the figure, 0 at the base and 1 at the head: `fuse_breach_surface.py` (sha1 3693d0c4ed) from `handoff/audit-r12-find-d6-s6`.
  Its `e2e_*_naming_breach` rows read 0 at both ends: they look for other key names than the ones chosen here.
- 80 cells, 0 bad, 56 with a notice; with `--drop`, 56 bad: `python3 dev/audit/harnesses/plan_breach_matrix.py`
- 85 mutants, 2 survivors, taken at b53638949c (two lines of `plan_breach.py` were simplified since): `python3 tools/audit/seat/mutant_run.py --diff <base>...HEAD`, killed by the D6-s6-01 checks of `tests/features_surface.py` run alone.
- 57 scenarios, no unclaimed drift, taken at c7aabf36ad (only the reader's type check changed since): `python3 tests/env_drift.py <base> --all`
- Budgets paid down, class_excess_loc 16375 to 16372 and module_excess_loc 21519 to 21517: `python3 tests/structure.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff <base>`

Sibling sweep, every key a solve writes to `predictive_info` against its readers outside the optimizer (32 keys):

- closed here: `power_cap_breach_c` and `dhw_floor_breach_c`; `mode_blocked_space` and `mode_blocked_dhw` are read as causes;
- no reader, and no text promises them: `dhw_usage_intensity_now`, `solar_peak_indices`. Diagnostics detail, left alone;
- every other key has a sensor, card or coordinator reader.

## Red checks

none. Every one of the 39 scripts `closure.py select` names was run and is green, in parts and not as one `run.sh` pass: 18 in
`GATE_SCOPE=auto GOLDEN_MODE=drift` runs of `tests/run.sh`, the others singly; `golden.py` by its drift form, `env_drift.py --all`. That gate caught two reds, both repaired here:
`class_ratchet.py` (P1, a boolean taken for a figure) and `entities.py` (the new module missing from `env_drift.py`'s closure).
The closures of all 38 scripts that import the new module are recorded here on Linux. The first `entities` recording was
merged with `--allow-failures`: it was red only on the three checks that ask for that entry. The later run passes all 3256.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
