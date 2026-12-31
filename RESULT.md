COMPLETE: batch files written and tried; no group blocks the closeout but its own; #4932 does not close and needs a home (file 04)

# roster-closing-ops

Roster read: `handoff/audit-r12-roster` at `073e388475`. Tree read: `e8abc421c1` (pull request 5033, which contains 5031 at `4f332347cf`); main was `dfbf802919`. Nothing on origin changed but this ref. All trials ran on a local bare copy.

## Read first

1. **A release condition is not met.** R12-SEAM-solver-tank-credit carry 2 and R12-OWNER-COMBI-LAYERED carry 0 carry the owner's condition of 25 December: no release for combi houses before the known live installation is compared against v11.2.0 on a matching layered plant. No such report, plant or test is in the tree at `e8abc421c1`. The batches keep both carries open and move them to round 13; they do not waive the condition.
2. Pull request 5033 says `tests/replay.py` (synthetic-dhw-only, 3.03 against 2.708) is repaired before the release. It is in the R12-ONE-ENGINE carry written here.
3. `tests / fast (3.14, 3/4)`, `tests / replay`, `tests / nightly-status` and `gate` were failed check runs on `e8abc421c1` when read.

## How to apply

Run from the directory that holds these files (`@texts/...` is relative to it). Replace the placeholders first: `<MERGE5031>`, `<MERGE5033>` (merge commits), `<RECORDS>` (merge commit of the records pull request), `<CLOSEOUT>` (commit of the closeout apply).

One `roster_queue.py run all --mark --batch --queue <file> ... --branch handoff/audit-r12-roster` per file, in this order:

| file | what | needs | tried |
|---|---|---|---|
| `00-bugs.txt` | the seven confirmed causes (`set-bugs`) | nothing | yes, rc 0 |
| `01-appends.txt` | 15 carries, briefs, issue homes | before 03: a moved group takes no carry afterwards | 15 of 15 |
| `02-marks.txt` | 8 carry marks | `<RECORDS>` | 8 of 8 |
| `03-stages.txt` | 40 edges, stages, notes | `<MERGE5031>`, `<MERGE5033>`, `<RECORDS>` | 40 of 40 (37 together, 3 after) |
| `04-4932-home.txt` | `wire-issue` #4932 on OWNER-COMBI-LAYERED (post-closure, so it no longer blocks) | apply it: #4932 stays open | accepted |
| `05-after-the-closeout-apply.txt` | the closeout group's own end | `<CLOSEOUT>` | accepted |

The files must stay separate: inside one batch `roster_queue.py` runs stage and edge ops first, and a `carries-open` group refuses `append-carry`.

## The form for "goes on in round 13"

The one the roster already uses (R12-TEXT-verify-dev, R12-LEDGERED-SURVIVORS): an `after` edge on R12-STAMP-ROUND-MAJOR, which `roster_lib.post_closure_groups` exempts from the closeout, the stage `carries-open`, and a `next_step` that starts "Round 13". `refused` would read as ruled out, `deferred` blocks the closeout.

A moved group may not stay in the `after` chain of the closeout group (a cycle). So `03` also removes moved groups from the edges of the finished groups in that chain (CLOSEOUT-CLEANUP, NZONE-SOLVER, ROUND-PLAYBOOK, SIMPLIFY-P10, FINDER-PAIRS, ONE-ENGINE-P1 and others; see the `set-after` lines). That drops history edges of done groups.

## The ten groups (all R12-)

| group | proposal | in the tree at e8abc421c1 | left |
|---|---|---|---|
| LATE-REPAIRS | finished by 5031 (first merge #5030 earlier) | 5031 head `4f332347cf` is an ancestor. Parts `two-notices` and `m1-delta-2finds` are there line for line; `late-repairs`, `safety-s0`, `late-4997-5003`, `l1-partb` are there with later edits (18 of 542, 99 of 270, 19 of 119, and part of l1-partb's lines differ; not traced one by one) | its own carry from 5031 (setup lane time, `--allow-known-d2-red`) goes into SETUP-TESTS' brief |
| SEAM-solver-tank-credit | moved | tank price `eacf481480` (`heat_price.py:51,64`); `_start_anchor`, which broke the held state on main, is gone (`a5b4956115`); carry 4 `4b6107abd8` (`heat_price.py:64-71`, `tests/guard_pins.py:14296`) | carry 2 (acceptance) |
| SIMPLIFY-P05 | moved | `2e1b06b0c7`, `b9636fc0e5` (`worker_pipe.py:107`, `ledger.py:1012`, `price_tiles.py:427`, `draw_range.py:418`) | no test that setup completes and the receipt stays on damaged files; carry 0 (stress rows) |
| SIMPLIFY-P08 | moved | `_start_anchor`, `_thermostat_demand_single`, `CAP_REPAIR_WORK` gone | `walk_to_shortfall`, `WALK_STEPS` (`dhw_charges.py:437,45`), `_with_group_continuation` (`optimizer.py:1592`) still there |
| SIMPLIFY-P10 | finished at the records merge | M30 gone, blend stays by the brief's own limit (`tariff.py:793`, `e7dcad0af3`) | the "M32 asked again" record is only on `handoff-wip/r12-m4-ready` (`closing-records.md` section 1) |
| OWNER-BUG-CAUSE | moved | fields and command, `8eb4a0f4f7` (#4961) | 0 rows with `caused_by`; `fix-review.md` does not ask the reviewer to confirm a cause |
| OWNER-SETUP-TESTS | moved | design built, `7ac9786796` (`tests/setup_outcomes.py`) | writes and releases not asserted; no shards; known installs and feature-off arm missing or partial; carries 1, 2 |
| OWNER-STATELESS-DOCS | moved | `3092440c68`, `e5f88abab7`, `8d8c15c19f`, `a3524eab85`; platform table on the records branch (carry 2) | no policy home for three rules or the six rulings (carry 0); round-number check reads the playbook only (carry 3) |
| OWNER-ROUND-PLAYBOOK | finished at the records merge | `75e91b6f67`, `26b42ae50c`; closeout refusal `f00b78feaf` (carry 0); `brief_lint.mjs:1088-1119` | the two dry walks are recorded only on the records branch; their six gaps go to TEXT-verify-dev |
| CLOSEOUT-CLEANUP | the closing itself | instrument `60032bc8eb` | the apply run; file 05 after it |

## The other groups 5033 touches

| group | proposal | proof | left |
|---|---|---|---|
| ONE-ENGINE | built by 5033, rest moved | carry 0: `stored_splits` `zone_learning.py:344`, `reanchored` `:396`, `read_groups` `inputs.py:1517` (`2a49ac99d8`; `read_groups` has no test of its own). Carry 1: `zone_learning.py:45`, `tests/features_model.py:14966-14972` (`77fbf7443a`) | carry 2 (`SplitZone.air_c`, `house_slab_c` still as before), 5031's three and 5033's carries |
| OWNER-COMBI-LAYERED | built by 5033, rest moved | carry 6 dismissed: no 135-minute sentence in the tree | carries 0 to 5 and 7 (7: `process_plant.py:207-225` reads the combi kind, no test of the drawn tank), and 5031/5033's carries |
| OWNER-MERGE-METHODS | finished at the records merge | `020edc4029` (#4983) | carry 0's figures are on the records branch |
| SEAM-actuation-feedback-P2 | moved | `0a62438dcd` (#4972); carry 2 dismissed on closing-records section 3 | carries 3 (worse Flow rows wait for the owner), 7, 9, 10 |

The records-branch proofs (`<RECORDS>` lines) are not in `e8abc421c1`. If the records pull request does not merge, do not apply them.

## Section C of TAG-LIST.md and the issues

| item | operation |
|---|---|
| 1, #4379 | carry and `wire-issue` on TEXT-verify-docs (01) |
| 2, playbook and round numbers | carries on TEXT-verify-dev (01) |
| 3, #3800 | into LEDGERED-SURVIVORS' brief (01) |
| #4978, #4979, #4980 | `wire-issue` on TEXT-verify-dev (01). All three are bot-filed "recurring friction" issues (harness, `fixer.md`, `gate-scoping.md`) |
| #4942 | can close once 5033 is merged, see below |
| #4932 | stays open; home in file 04 |

### #4942, measured at e8abc421c1

The issue's own script, run at `e8abc421c1` (pump 5 kW, limit 3.0 kW all day, one 24 h solve):

```
combi 300 L | limit 3.0 kW | steps over 0 | highest heating + hot water 3.0
combi 500 L | limit 3.0 kW | steps over 0 | highest heating + hot water 3.0
null, 300 L buffer and a hot water tank of its own | limit 3.0 kW | steps over 0 | highest heating + hot water 3.0
```

The issue reports 6.00 kW on v11.3.0.

### #4932, measured at e8abc421c1: stays open

The harness behind the issue (`ciproxy/job-layered-text-e404079a`, `HOURS=36 ARMS="split top" HOUSES="1 2 0 12"`), 40 of 40 lives, ported by two lines (`measure/4932-live.diff`: the old combi option taken through the product's upgrade, so the store is "unasked" and planned as layered). Full table: `measure/4932-table.txt`. `split` is two tanks, `top` is the combi option on.

| house | lowest room, combi / two tanks | under minimum, combi / two tanks |
|---|---|---|
| layered 21 K | 21.03 / 21.68 | 35.36 / 2.99 |
| layered 10 K | 21.35 / 21.82 | 16.17 / 0.48 |
| fully mixed | 22.80 / 22.83 | 0.00 / 0.00 |
| about 6 K | 22.50 / 22.69 | 0.00 / 0.00 |

Far better than the issue's first run (lowest room 19.1 and 19.7, under 144.5 and 141.2), but the issue's "done when" (no separated row colder than the two-tank setup beyond the spread between equal runs) is not met. Limits: the harness gives only a price spread, not a room-temperature spread; it feeds the top probe as both tank readings, so a second probe is not measured; the setup help and `docs/configuration.md` part of "done when" was not checked.

## What still refuses, over the result of 00 to 03 (placeholders filled with dummies)

| check | result |
|---|---|
| `loop_ledger.py --require-recorded --round 12` | rc 0 from the records tree (`handoff-wip/r12-m4-ready`). From main `dfbf802919` it refused (rc 2): no verdict register in that clone, and R12-OWNER-PROCESS-FLOW-OVERHAUL `caused_by` |
| `brief_lint.mjs` | 0 errors at each batch (main's copy) |
| closeout group blockers (`roster_lib`) | none besides CLOSEOUT-CLEANUP itself |
| `closeout.py` dry, records tree | `--apply` would refuse: 8 round documents still under `dev/programme/`; step in-main: four state documents not on main, and the roster cites handoff branches bare (the retarget step of the records finish); step issues: #4932 only (file 04 is its home; that run was before 04); refs and local ok, with 793 tags and deletes and 9996 refs kept, so "at most 4 branches" is not met by this run |
