R11-OUTSIDE-RUNS-RESIDUE carry 3 (item 0af54cf3): design notes d3 and d6 of the hot-water short-charge group, built against the outside contributor Bankaifan's minute-resolution recording. Source: #3529, comment 7556716141, posted 2026-12-09. Window 2026-12-05 00:00 to 2026-12-08 00:00, Europe/Berlin, made with `tools/replay/export.py --days 3 --end 2026-12-08`. The archive's own `--check` reads `0 violation(s)` here too.

The recording settles d6. A hot-water share entered from running heating is not a warm start. Four charges in the window were entered that way. The supply passed the tank 1.5, 7 and 14.5 min after the entry. The fourth, 3 min long (2026-12-07 12:51), never passed it. So such a share that an idle step ends is a charge the stop cuts short. R1 (`duty_legs._with_minimums`) read it as part of the mode run the idle step continued, and served 5 min. `duty_legs._mode_runs` now ends the cut run before the first idle step right of it, as well as starting it at an entry from a stop. R2 and the join to the leg the pump is in are unchanged. Only a space-first split step can move: a hot-water-first share ends on its own step's heating leg.

### The brief's carries

- **Carry 3** (item 0af54cf3; design notes d3 and d6): built in this pull request.
  - d6: built as above. Failing test first: `carry 0af54cf3 (Bankaifan's recording): ...` in `tests/features_plan.py`. At the merge base with the test added it reads `1 of 165 FEATURE CHECKS (PLAN SEAM) FAILED`. At the head it reads `ALL 165 FEATURE CHECKS (PLAN SEAM) PASSED`.
  - d3: the series it asked for is now in the tree. That is the fixture below and `dev/audit/harnesses/dhw_short_charge.py series`, which prints each charge's approach (entry to supply above tank). A learned approach is a new learner. No design exists for it, and a new feature is designed and reviewed before it is built. So d3's learner is carried pending that ruling, under `## Forward-carry`. The measured approach sits inside what the configured minimum can already express: 1.5 to 15.5 min where it passed, against `LEG_MIN_MAX_MINUTES` 15.
- **Departure from the approved design**, raised here: design/R11-OUTSIDE-DHW-SHORT-CHARGE 4e70edba68 section 3 states "A leg followed by idle steps keeps today's run length". Its point 1 keeps the exit side only because the running-heating case was "unmeasured for what followed it", and its note d6 names this series as the instrument. The fixture now measures that case. So the exit side is cut at an idle step and nowhere else, and point 1's own case (`plan_legs([0,1,0,0], [0,0.5,0,0], 0.5, LegRule("space", None, 0, 10))`) moves from space 10 / dhw 5 to space 5 / dhw 10. The test that pinned the old reading is replaced by the new check.

### The fixture

`dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json` (sha1 `157920d1909fa63b43c490d36526a117d959955f`, 140 kB) is written by `python3 -I dev/audit/harnesses/dhw_short_charge.py cut <archive> --out <fixture>`. It is in the replay lane's `hpo-replay/1` format, and `tools/replay/export.py --check` reads `0 violation(s)` on it.
- What it keeps: the format, time zone and window. The four entry options that name the roles of supply, tank, power and compressor frequency, which the check needs to read those ids as roles. Five entities (those four and the masked operating-mode sensor `sensor.e_7ed5f45e6c`), each from 10 min before to 10 min after each of the six hot-water charges. Every operating-mode row is kept. Each value keeps the row in force at each 15 s instant, as time and state only.
- What it strips beyond `export.py`'s masking: the rest of the config entry, including its location option; every other input and every published entity; and every attribute. A scan of every string left (`scan.py`, any string that is not a number, ISO time or entity id) reads only the format tag, the time zone and the mode states `heating`, `hot_water`, `no_request`, `defrost`.
- Why not `tests/replay/`: that lane globs the directory and replays each fixture through the coordinator on the quarter-hour grid (`tools/replay/cut_day.py`). The minute series would be dropped there, and the job's time would grow. The fixture sits beside the harness that reads it, under `dev/audit/` (an INERT prefix).

### D12 combination matrix

Axes this change reaches: the leg rule's order (hot water first, the default, or space first, latched by the duty-switch learner), the leg the pump is in as the plan starts (`before` idle, heating or hot water, running or stopped), the hot-water minimum (0 or 10), and hot water present or absent. `_mode_runs` reads only the plan's two power arrays, the floor and the rule. Buffer, secondary heat, mixing valve, control surface, optional sensors, emitters, zones and cooling do not reach it.

| order | plan start | hot-water share | dhw_min | base -> head | tested by |
|---|---|---|---|---|---|
| space first | stopped (idle step before) | after heating in its step, idle after | 10 | space 10 / dhw 5 -> space 5 / dhw 10 | `space first, idle after` |
| space first | any | the same, hot water again after the stop | 10 | 5 -> 10 | `space first, idle then hot water` |
| space first | running heating (`before` SPACE) | step 0, idle after | 10 | 5 -> 10 | `step 0 from running heating, idle after` |
| space first | any | heating step after | 10 | 10 at both (control) | `control, heating after` |
| space first | any | the plan's last step, nothing known right of it | 10 | 10 at both (control) | `control, the plan's end` |
| space first | any | continuing into a hot-water step | 10 | 5 at both (null) | `null, a continuing charge` |
| hot water first | from heating | heating leg after, in its step | 10 | 10 at both | `unchanged, hot water first` |
| hot water first | from a stop | entry cut (#3805) | 10 | 10 at both | `after an idle step` and the existing entry checks |
| hot water first | running hot water (joined) | step 0 | 10 | 5 at both | `#3805 (Bankaifan): step 0's hot-water leg ...` null |
| any | any | any | 0 | unchanged | sweep: `moved_dhw_first_or_off` |
| any | any | none (hot water off) | any | unchanged: no hot-water leg | sweep rows with hot water 0 |

The sweep (`dhw_short_charge.py sweep --base`) covers every row over every 4-step plan. Null control on installs not reaching the change: with hot water first, the default rule every install starts on, or dhw_min 0, no step moves. So no golden built on the default rule can move.

## Head

`542b28cf67fd201322e5f82aa9aef4a6de335f3e`, measured on `origin/main` `53a7d0b2c4377239a35341e4a17fb4f36a944d29` (the merge base), 2026-12-09. This delta has two commits on top of `c64b5535e4a861718c728cb8a3037eb36026848f`, which the reviewer passed as `merge c64b5535 pending-ci`. Both repair reds at that head (run 48378619782):
- `b555581978`: R1's docstring in `duty_legs._with_minimums` had one sentence over 40 words, and the comment ratchet refused it. It is now two sentences, with the same content.
- `542b28cf67`: `tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json`, written by `python3 tests/mutation_table.py --pin-killed --base origin/main`.

## Mutation proof

The killing check is `env PYTHONPATH=tests/hastub:custom_components:tests python3 tests/features_plan.py`. The diff adds four production lines, and `--list` draws no `LINE_REVERT` on them. Every mutant is a hand spec (`--spec`), run with `python3 tools/audit/seat/mutant_run.py --probe --diff d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4...HEAD --spec mutants.json --cmd '<that check>'`:

Run at `591c2842f7` (`../mutants.json`, 8 mutants):
- `revert: cut run ends at the run's end (e_idx), not before the first idle step` (`cut_end + 1` -> `e_idx + 1`, the fix's own revert): `PROOF ... killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`. Red on `carry 0af54cf3 (Bankaifan's recording): ...`, which reads today's `space:10 dhw:5` for the three idle-after rows.
- `stop predicate inverted (first != IDLE)`: `PROOF ... killed by tests/features_plan.py`.
- `CONST_SWAP repeat 3`: `PROOF ... killed by tests/features_plan.py`.
- `end at the stop slot itself (next_stop, not next_stop - 1)`: `PROOF ... killed by tests/features_plan.py`.
- `CONST_SWAP next_stop - 2`: `PROOF ... killed by tests/features_plan.py`.
- `CONST_SWAP cut_end + 2`: `PROOF ... killed by tests/features_plan.py`.
- `no-stop sentinel idx[-1]` and `CONST_SWAP idx[-2]`: `SURVIVED`. Under either, a space-first share that ends the plan reads 0 min, not 5, and R1 serves the step whole hot water (`dhw:15`), not `space:5 dhw:10`. The check now holds that row (`control, the plan's end`, commit `a7d1bacd4a`). Its value is the same at the base and the head, because nothing is known right of the plan's end.

Run at `a7d1bacd4a` (`../mutants2.json`):
- `no-stop sentinel idx[-1]`: `PROOF ... killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`.
- `CONST_SWAP idx[-2]`: `PROOF ... killed by tests/features_plan.py`.
- `CLAMP_DROP line 188: the cut end not capped at the run's end` (`ci_predict.py`'s one `ADDED UNPINNED` site): `PROOF ... killed by tests/features_plan.py`. Uncapped, a hot-water leg followed by heating counts that heating as its own run.

One site was deleted instead of pinned: a floor of the cut end at the slot itself (`np.maximum(next_stop - 1, idx)`). It changed only idle slots, which R1 never reads, so no check could kill it (commit `23f9ad1742`).

## Null control

- Points the change does not touch read the same at both ends. Over every 4-step plan (104976 per arm, 24 arms), `moved_elsewhere=0`: no step moved that is not a space-first split step whose hot-water leg an idle step follows. Hot water first or dhw_min 0: `moved_dhw_first_or_off=0`.
- The recording's null: the supply read below the tank at the entry of all six charges (31.4/45.9, 25.9/42.7, 25.2/44.6, 31.0/44.6, 36.3/45.2, 30.2/48.9), so no approach is 0 by construction.

## Figures

- Charges: `python3 -I dev/audit/harnesses/dhw_short_charge.py series dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json`. Rule: a charge is a run of the operating-mode sensor in `hot_water`. "From" is `stop` where the compressor read 0 Hz just before the entry. The approach is the minutes to the first supply reading above the tank reading in force.

  | entry (local) | from | minutes | approach |
  |---|---|---|---|
  | 2026-12-05 06:52 | running heating | 44.1 | 14.5 |
  | 2026-12-05 09:44 | stop | 34.8 | 15.5 |
  | 2026-12-05 10:39 | stop | 1.5 | never |
  | 2026-12-05 12:01 | running heating | 37.1 | 1.5 |
  | 2026-12-06 23:35 | running heating | 39.0 | 7.0 |
  | 2026-12-07 12:51 | running heating | 3.0 | never |

  The contributor's comment lists five charges. The sixth, 10:39 on 2026-12-05, is a 1.5-min entry that turned to heating at once.
- Sweep: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/dhw_short_charge.py sweep --base <merge-base worktree>`. Rule: `exit_short` counts split steps whose last leg is hot water, an idle step right of it, served under dhw_min. In each space-first arm at dhw_min 10 it reads base 11664 -> head 0, with `moved=11664 moved_elsewhere=0`. In every other arm it reads 0 moved. `TOTAL moved_elsewhere=0 moved_dhw_first_or_off=0`.
- Failing test first: `tests/features_plan.py` at the merge base's production with the test added: `1 of 165 FEATURE CHECKS (PLAN SEAM) FAILED`, on the new check only. At the head: `ALL 165 FEATURE CHECKS (PLAN SEAM) PASSED`.
- Scope: `python3 tests/closure.py select --diff d6da72aa8c`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Run here: `tests/features_plan.py`, `tests/structure.py` (`STRUCTURE RATCHET PASSED`) and `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`, after `tools/pr/ci_predict.py --apply-inert` wrote its INERT READS entry for the new harness). The rest is left to CI, which is the authority (owner ruling: scoped prepr only).
- Claim files: byte-identical to the merge base (no claim made).
- Repair delta at `542b28cf67`: `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: the comment-ratchet line `ok`, with `FAIL` at `c64b5535` (CI job 148578173052) as the null control. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `1 pinned, 0 left unpinned`, null control `NULL_COMMENT survived every driver`.

## Red checks

- `tests / mutation` (job 148571921463 at `c64b5535`): `MUTATION TABLE REFUSED -- 669 unpinned site(s) against 668`, on the one added site `duty_legs.py:188 CLAMP_DROP`. This diff introduced it. `tests / mutation-autofix` (job 148608512219) reported `skip-measure-failed -- THE REPAIR DID NOT HAPPEN`, so no bot pin was coming. Repaired in `542b28cf67` by `--pin-killed`: `pinned custom_components/heatpump_optimizer/duty_legs.py:188 CLAMP_DROP -- killed by tests/features_plan.py`, `PIN KILLED: 1 pinned, 0 left unpinned`. The same run's null control, `duty_legs.py:33 NULL_COMMENT`, survived every driver. Cheaper detector: `ci_predict.py`. `prepr.sh` already runs it, and it predicted this red before the first push. The red stayed because the body relied on the autofix instead of pinning. No new detector is owed.
- `tests / mutation-autofix` (job 148608512219): red because it reported `skip-measure-failed`. Its repair is the pin above, so the cause is the same and no separate detector is owed.
- `tests / fast (3.14, 2/4)` (job 148578173052): `tests/doc_claims.py` failed one check: `FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE custom_components/heatpump_optimizer/duty_legs.py: long units 0 -> 1; new: "R1: a hot-water run, cut at its entry from a stop and ..."]`. This diff introduced it. Repaired in `b555581978`. At the head: `ok   no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)`, and no `FAIL` line in `doc_claims.py`'s output. Cheaper detector: `doc_claims.py`'s comment ratchet already runs in prepr's code lane. The owner's ruling runs prepr with `PREPR_SKIP_CODE=1`, so that lane did not run here. A local run of the one script costs about 160 s. Recorded here as a finding, with no detector built. The ratchet's `--text-only` arm is the cheap one: `ok comment ratchet self-test (40-word rule, per-file and total compares, --text-only arms)`.
- `tests / nightly-status`: main's known red (#4183), not owed by this diff.

## Unpinned sites

Rule: every `ADDED UNPINNED` site `python3 tools/pr/ci_predict.py --base origin/main` prints at the head. At `542b28cf67` it prints none: `CI PREDICT: no closures, fast, governance or instrument red predicted against 53a7d0b2c437`. At `c64b5535` it printed `duty_legs.py:188 CLAMP_DROP`. That site is now pinned under `killed_by` (`## Red checks`).

## Forward-carry

- d3's learned approach: a per-install learner of the minutes from a hot-water entry to the supply passing the tank. It would set the hot-water minimum from the recorded series instead of the configured 10, and the fixture and `dhw_short_charge.py series` are its input. It is a new learner with no design, so it needs a design and a design review before a fixer (the owner's design-first rule), and the owner to rule whether it is wanted. On this install the configured minimum already covers 4 of the 4 approaches that passed within 15 min. No live group owns the duty-leg seam, and this group is at `carries-open`, so it cannot hold the item. Carry: R11-OUTSIDE-RUNS-RESIDUE | dismissed: not built here, a new learner needs a design and the owner's ruling first; the fixture and `dhw_short_charge.py series` are its input, and this seat's return asks the orchestrator to put it to the owner
- The 2026-12-07 12:51 charge was not planned. The pump started it itself in `heating_dhw`, the mode the integration wrote at a restart (12:42:17). The first plan's `heating` write at 12:54:13 ended it after 3 min. The leg record (`duty_switch._Record.leg`) follows the integration's writes only, so `_kept_leg` cannot keep a hot-water leg the pump entered on its own. This is design note d2's class of short releases from no leg rule. No configured input says which duty the pump serves in its combined mode: the operating-mode sensor is an extra entity in this export, not a role, and the running signal reads on or off only. So no leg rule can keep that charge. Keeping it needs a new input role. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE | dismissed: no configured input reads the duty a combined mode serves, so no leg rule can see the charge

## Friction

- seat-identity-pin: contradiction: the local brief's `git config user.name hpo-fixer && git config user.email ...` writes the checkout's shared `.git/config`, which every worktree of it reads, the orchestrator's included. The session's `GIT_AUTHOR_*`/`GIT_COMMITTER_*` environment also overrides it, so the first two commits were authored `tvofi`. This seat restored the shared config and pinned the identity with `git config --worktree` and the environment per command, then re-authored both commits before any push. Carry: dismissed: a local dispatch-text issue, reported to the orchestrator in this seat's return
- prepr-closures: cost: prepr ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` per the owner's ruling; closures-autofix covers the pull request. Carry: dismissed: owner ruling, CI is the authority

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`. The fixture is cut from data the contributor posted for this purpose on #3529.

