Mutation-test debt for `custom_components/heatpump_optimizer/manual_plan.py` (R11-MUTPIN-manual-plan). Lands the four pins the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/manual_plan` of 2c0a0337c2), applied with `mutation_table.apply_drained` against this tree (result `changed`; `git diff --stat 004f30d3f5 66f542ec14 -- custom_components/heatpump_optimizer/manual_plan.py tests/manual_plan.py` is empty, so every pin re-keyed and none dropped), and kills the six sites no closure driver killed with a new `test_boundaries` in `tests/manual_plan.py`, the script that already owns `parse_channel`, `ManualOverride` and `build_override`. The same checks also kill `build_override CMP_BOUND bc7e64fc` (`expires_at == now`), which was a `gap` survivor_triage; that triage retires and the site is pinned instead. Kill rate: 11 killed / 11 sites in scope (5 sites under the 4 drained pins, 6 by the new checks); 0 equivalent, 0 gap; plus the one former `gap` now killed, so the module holds no triage at all. The survivor register row `manual_plan.py:parse_channel GUARD_OFF 1375fd1e` retires with its pin (`record_survivors`' rule: a row stays only while its anchor is unpinned). Re-measured at the merge base 66f542ec14: the 11 unpinned sites are the box's 6 survivors plus its 5 killed sites, at the same lines; no other PR pinned any of them, so none is out of scope.

The six survivors (and the former gap) and what now kills each, every check in `test_boundaries`:

- `_parse_dt GUARD_OFF 91757f64` (L91 `if isinstance(value, datetime):` to `if False:`): a slot given as datetime objects was refused as "expected an ISO 8601 datetime". Check: `datetime slot bounds are accepted unchanged`.
- `parse_channel GUARD_OFF 1375fd1e` (L114 `if not isinstance(raw, (list, tuple)):` to `if False:`): an empty mapping or empty string iterated to nothing and became `[]`, "off for the whole period"; a number raised TypeError, not ManualPlanError. Checks: `an empty mapping / an empty string / a number as a channel is a ManualPlanError`.
- `parse_channel CMP_BOUND ddcba4cb` (L135 `<` to `<=`): back-to-back slots were refused as overlapping. Check: `back-to-back slots (one ends where the next starts) are accepted`.
- `ManualOverride.is_expired CMP_BOUND 3514ea5b` (L175 `>=` to `>`): at the expiry instant the override still applied. Check: `is_expired at the expiry instant` (with `not expired one second before it` as the other side).
- `ManualOverride.channel_pins CMP_BOUND 6eb51406` (L201 `>` to `>=`): a one-step horizon with no `step_length` indexed `step_starts[1]` and raised IndexError. Check: `a one-step horizon gets one pin, forced off`.
- `build_override CMP_BOUND bc7e64fc` (L295 `<=` to `<`, former gap): an expiry equal to now was accepted. Check: `expires_at == now is refused as not in the future` (with `expires_at one second after now is kept`).
- `build_override CMP_BOUND 72f713eb` (L305 `>` to `>=`): an expiry exactly on the window edge, given in another offset, was replaced by the cap in `now`'s zone, so `to_dict` persisted a different string for the same instant. Check: `an expiry on the window edge keeps the caller's offset` (with `an expiry one second past the edge is clamped to the edge`).

D12 combination matrix: no `custom_components/` or `www/` line changes, so no production behaviour moves and every golden is untouched by construction; the D12 axes (buffer, secondary heat, mixing valve, DHW, control surface, optional sensors, emitters, zones, cooling) do not reach slot parsing or expiry arithmetic, which take no configuration, so no row is reachable. The axes the new checks enumerate are the input's own, each row asserted in `tests/manual_plan.py`:

| input | value | result asserted |
|---|---|---|
| channel container | list of datetime-object slots | accepted unchanged (new) |
| channel container | `{}`, `""`, `5` | ManualPlanError (new) |
| slot adjacency | end == next start | accepted (new) |
| slot adjacency | end > next start | ManualPlanError (existing) |
| `is_expired(t)` | t == expiry / t = expiry - 1 s | True / False (new) |
| horizon length | 1 step, no step_length | one pin (new) |
| `expires_at` vs now | == now / now + 1 s / < now | refused / kept / refused (new, new, existing) |
| `expires_at` vs window cap | == cap in another offset / cap + 1 s | kept as given / clamped to cap (new) |

## Head

`ca4ddfe72dd2fa39bc3d2fb029d306e3014e25c8` merges origin/main 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe into `3076d37596296683f797919550c295f119fc90f7`, resolving a conflict in `tests/mutation_survivors.json`: main had added 73 rows and removed 5 (none of them a `manual_plan.py` row), and this branch had removed only `manual_plan.py:parse_channel GUARD_OFF 1375fd1e`; no key was touched by both sides. Merged file = main's file with that one key removed, checked by loading base, both sides and the result as JSON (230 keys, each once, `json.dumps(indent=2, sort_keys=True)` byte-equal to the file). `git diff origin/main HEAD -- tests/mutation_survivors.json` removes only that 5-line row; `git diff 3076d37596 HEAD -- tests/mutation_survivors.json` removes only main's 5 retired rows. `tests/mutation_ledger/killed_by/manual_plan.py/_slots_to_payload.GUARD_OFF.242aa734.json` drops out of the delta because main recorded the same file byte-identically (3e2f2b2896, `ci: record nightly kills`). No production line moved; `manual_plan.py` and `tests/manual_plan.py` are byte-identical to the previous head. Null control at ca4ddfe72d: this branch's `tests/manual_plan.py` reads `ALL 144 manual plan checks PASSED` and main's copy of the same script reads `ALL 132 manual plan checks PASSED`.

`3076d37596296683f797919550c295f119fc90f7` merges the authored code head `60ec6fe147d8b077138b9e3810ed83c26aefcf35` and then merges origin/main `7a0615c593` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`8eeecf004fd1e95e531c82a603c7d597a748fb87` merges the authored code head `60ec6fe147d8b077138b9e3810ed83c26aefcf35` and then merges origin/main `9cd3b1e48e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`60ec6fe147d8b077138b9e3810ed83c26aefcf35`, a merge of origin/main 3deb75ef5484b98c6538d51ecb619c0946935181 (2026-12-07) into `c840212e7a4cb303dcb70aa88fdd1dc9c1536936`, resolving a conflict in `tests/mutation_survivors.json`: the union of both sides, main's added rows kept and this branch's removal of `manual_plan.py:parse_channel GUARD_OFF 1375fd1e` kept (merged file = main's with that one key removed, checked by loading both as JSON). `git diff --stat origin/main HEAD` names the same 15 paths with the same 153+/11- as the pre-merge delta; no production line moved. Merge base 3deb75ef5484b98c6538d51ecb619c0946935181 (= origin/main at 2026-12-07T06:26Z). The mutation proof below was taken at 634242ef67 and its pins re-proven at 5b5956f689; `manual_plan.py` and `tests/manual_plan.py` are byte-identical between that head and this one.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/manual_plan.py'`, the spec the seven sites' own mutants (`old` = the source line, `new` = `if False:` for both GUARD_OFF sites, the one bound moved for each CMP_BOUND), at 634242ef67 (the commit adding the checks; the head adds only ledger rows to it):

```
mutant_run: per-mutant timeout 60s = max(60, 3 x max(tests/manual_plan.py recorded 6s, this host's baseline 6.2s))
SURVIVED NULL
KILLED L91
KILLED L114
KILLED L135
KILLED L175
KILLED L201
KILLED L295
KILLED L305
```

and the same spec and command at 5e31b97e31 (an ancestor of the merge base with byte-identical `manual_plan.py` and `tests/manual_plan.py`), without the new checks:

```
SURVIVED NULL
SURVIVED L91
SURVIVED L114
SURVIVED L135
SURVIVED L175
SURVIVED L201
SURVIVED L295
SURVIVED L305
```

Each mutant applied alone fails its own check and no other new one (`FAIL` lines of `tests/manual_plan.py` under each): L91 `datetime slot bounds are accepted unchanged`; L114 the three `... as a channel is a ManualPlanError` checks (`got none`, `got none`, `got TypeError`); L135 `back-to-back slots ...`; L175 `is_expired at the expiry instant`; L201 `a one-step horizon gets one pin, forced off` (`got 'IndexError: list index out of range'`); L295 `expires_at == now is refused as not in the future`; L305 `an expiry on the window edge keeps the caller's offset` (`stored 2026-01-15T20:00:00+00:00 for 2026-01-15T21:00:00+01:00`).

The four drained pins re-proven at the head, same command: `SURVIVED NULL`, `KILLED L121_GUARD_OFF`, `KILLED L145_GUARD_OFF`, `KILLED L217_CMP_BOUND_a`, `KILLED L217_CMP_BOUND_b`, `KILLED L219_RETURN_DEL`.

## Null control

The NULL mutant (no edit) SURVIVED in every run above. The unmutated head passes `tests/manual_plan.py` (`ALL 144 manual plan checks PASSED`), the twelve new checks among them. The drain's own null control, `manual_plan.py:39 NULL_COMMENT`, survived every driver (`seats/manual_plan/drain.log`).

## Figures

- manual_plan.py unpinned sites, base 11 -> head 0 (base 3deb75ef54, head 60ec6fe147): `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/manual_plan.py'` per LISTED operator, counting `UNPINNED` rows; GUARD_OFF 4 -> 0 (20 listed), CMP_BOUND 6 -> 0 (10 listed), RETURN_DEL 1 -> 0 (10 listed); BOOLOP (2 listed) and CONST (2 listed) 0 at both; CLAMP_DROP and RAISE_DEL list none. Null control for the count: the base reading of 11, which a rule missing the sites would read as 0.
- Kill rate: 11 killed / 11 in scope (5 by the 4 drained pins, 6 by new checks); equivalent 0; gap 0. Sites in scope = the base's UNPINNED manual_plan.py rows of `--list` over every LISTED operator. Former gap converted to a kill: 1 (`build_override CMP_BOUND bc7e64fc`).
- Survivor rows for manual_plan.py: `grep -c heatpump_optimizer/manual_plan.py tests/mutation_survivors.json` reads 1 at base, 0 at head; `ls tests/mutation_ledger/survivor_triage/manual_plan.py | wc -l` reads 1 at base, the directory is absent at head.
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head rewrites nothing (`git status --short` empty after it).
- Scope at ca4ddfe72d (merge base 2d1d24a48c): `python3 tests/closure.py select --diff 2d1d24a48c` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 461 checks PASSED`, `tests/entities.py` `ALL 2926 ENTITY CHECKS PASSED`, `tests/manual_plan.py` `ALL 144 manual plan checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `governance / instrument-self-tests` (run 47775632171): inherited, not this branch's. The failing steps end `FAIL SCOPES null: the planned shape ... passes check_scopes` (owner_only_channel.py) and `FAIL D1/D2 mode=cells` (check_scopes.py): D5 ledger seat s6 holds 4504 of 4500 units at main 9cd3b1e4, in no file this diff touches. Owner: hotfix PR #4182 (r11-hotfix-main-isd-9cd3b1e4).
- `tests / nightly-status` (run 47775632171): inherited, not this branch's. It fails on main's scheduled Nightly `slow` lane (`cycle_cost` replay `owner-2026-10-30-away.json: cpu_ratio 605.5 over its budget 589.7`, Nightly run 47725304194); this diff touches no production code. Owner: fixer-r11-nightly-slow-lane-r2, in flight. Unrequired check.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



