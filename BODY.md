R11-SEAM-MODE-LABEL-SPLICE, part 1 of 1: a repair that names the heat pump's mode now names it in the user's language. `pump_mode.ModeCapability.label` is hard-coded English. `supply_hold.note_cooling` and `supply_hold.return_heating` passed it as `{mode}` into `pump_mode_cooling` and `pump_mode_cooling_kept`, so da, de, fi, nb and sv rendered an English word inside their own sentence (#3798's class; reported by #4222, item 707f90bc). The seam rule in `## Figures` found a third splice of the same label: `coordinator._check_pump_mode_expired` passes it to `pump_mode_unreadable`. This diff closes that one too.

- `ModeCapability.text_key` is the mode's suffix in a catalogue key: its device enum value lowercased, or `unknown` for `FULL_CAPABILITY`. `issues.set_issue` takes an optional `translation_key`, which defaults to the issue id as before.
- Each repair keeps its issue id. That keeps clearing, deduplication and a user's dismissal unchanged. Each repair raises the catalogue text `<issue id>_<text_key>`:
  - `pump_mode_cooling_{cool,cooldhw}` and `pump_mode_cooling_kept_{cool,cooldhw}`, the two modes with `cooling` set in `pump_mode.MODES`;
  - `pump_mode_unreadable_{cool,heat,dhw,cooldhw,heatdhw,unknown}`, every mode plus the fallback.
- Each text has the mode's name written into it, in `strings.json` and in all six shipped catalogues. The en text is the old template with the label filled in. `{hours}` stays a placeholder.
- The English log lines are unchanged.

Alternatives and why they lost:
- Translate the label server-side, with `async_get_translations` on `hass.config.language`. This adds a second translation path beside the repairs mechanism, which already renders one text per key. It is the alternative #4219 also rejected.
- Drop the mode from the text. This loses what the user needs to act on, and the en text would no longer be byte-identical.
- A new issue id per mode. Leaving a mode would then have to clear every sibling id, and a user's dismissal would not carry across modes. A translation key that is separate from the issue id changes neither.
- A hand-written word slug per mode, such as `hot_water`, stored as a new field on every `ModeCapability`. This duplicates the enum key the table already has.

## Head

`e55be8e4b9a41d2f295d36ef34a1dcf4688b5a39` is the code head: one commit on the merge below, which splits the unioned `set_issue` docstring sentence in two, because at `36163b9e` `tests/doc_claims.py`'s comment ratchet refused it (`REFUSE custom_components/heatpump_optimizer/issues.py: long units 0 -> 1`). At `e55be8e4`, `python3 tests/doc_claims.py` prints `ALL 473 checks PASSED`.

Checks at the merge (origin/main `cd983524fb`, 2026-12-12T21:50Z): `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 35 script(s) run, 6 scoped out`. `GATE_SCOPE=auto ./tests/run.sh` at `36163b9e` failed 2 scripts, both answered: `tests/golden.py`, run without `GOLDEN_MODE=drift`, which then passes with it (`GOLDEN_MODE=drift python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s)`); and `tests/doc_claims.py`, repaired by `e55be8e4` as stated above. Among the gate's other `ok` lines were `tests/features.py` (main's #3798 `price_feed_stale` placeholder checks), `tests/features_actuation.py` (this PR's mode-label census), `tests/entities.py`, `tests/stress.py` and `tests/structure.py`. At `e55be8e4`: `python3 tests/features_actuation.py` prints `ALL 137 FEATURE CHECKS (ACTUATION SEAM) PASSED`; `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `cloud-setup.sh --kernels python3 tests/features_actuation.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`; `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`; `python3 tests/closure.py check` was not run: it requires `--in-dir`, the traces prepr's closures step records, which `PREPR_SKIP_CLOSURES=1` skips, leaving `closures-autofix` to cover the pull request; `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0`.

`36163b9e76171c45edb6ded531bb758b1f90882d` merges origin/main `cd983524fb` (2026-12-12T20:25Z) into the live head `3f044b78e28332816243c7b46658d9b416c179ae` (`git merge`, through the `claimnotes` and `ledgermerge` drivers). One hand-resolved file: `custom_components/heatpump_optimizer/issues.py`, the `set_issue` docstring only. Both sides had added the same `translation_key` parameter and the same `translation_key or issue_id` line, each with its own docstring sentence; the resolution keeps one sentence that unions both reasons (main's "a variant of the issue's text", this PR's "one text per value a placeholder would splice untranslated"). The code lines are byte-identical on both sides. `ledger_merge.py` resolved `tests/structure_budgets.json` key by key: main's baseline less this PR's own -6 on `class_excess_loc`, `max_class_loc` and `module_excess_loc` (16839, 7552, 21571), no raise; `python3 tests/structure.py` at `36163b9e` prints `STRUCTURE RATCHET PASSED`, with each of the three recorded values equal to its measured value (`ok   class_excess_loc 16839 <= 16839`, `ok   max_class_loc 7552 <= 7552`, `ok   module_excess_loc 21571 <= 21571`). The claim files are untouched.

`3f044b78e28332816243c7b46658d9b416c179ae` merges the authored code head `bc18b17435cd1defa70c4aa2870367badb82b492` and then merges origin/main `06ec32cd4e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`bc18b17435cd1defa70c4aa2870367badb82b492` merges origin/main `7f730058b1` into the live head `d69241ac8e4e4f46c15c62ae496a1a7a7e163f3a` (`git merge`, through the `claimnotes` and `ledgermerge` drivers; `ledger_merge.py` resolved `tests/structure_budgets.json` and `tests/closures.json` key by key; no hand resolution, the code head unchanged). `d69241ac` and `83a73d6c` are bot commits (`ci: re-record closures`, `ci: pin killed mutants`) on `e1e359971dca4502198777e611257c41e485d533`, the merge verdict's head.

`e1e359971dca4502198777e611257c41e485d533` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4247.md`. The authored code head is `ab7d51473e259f6d398374e52f28af77b88df183`.

`011d2e300748605c848f2e786ae16eaa95268465` merges origin/main `dc0facbae7` into the authored code head `ab7d51473e259f6d398374e52f28af77b88df183` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`ab7d51473e259f6d398374e52f28af77b88df183`, measured on merge base `edae518476f1ae787407ca818df01437cad956bb` (origin/main at `edae518476f1ae787407ca818df01437cad956bb`, `2026-12-12T10:40Z`). `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are untouched: this PR claims nothing.

## Mutation proof

Each line below is a `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'` `PROOF` line. Every mutant `--list` draws is listed:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:285 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/issues.py:53 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:276 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:315 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:276 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:276 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:315 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/supply_hold.py:315 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5889 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/issues.py:50 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_mode.py:97 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

At the first head (`6a1d40ea`), `coordinator.py:285 LINE_REVERT` printed `SURVIVED`. The census drove `FULL_CAPABILITY` but not a coordinator with no mode ever reported. `bb6f63a9` adds that row, and the mutant is now killed.

The probes ran between `6a1d40ea` and `686484fc`. The two commits after them, `5b8cd2d6` and `ab7d5147`, change only the census's import route and a comment, and no production line.

Hand mutants for lines that `--list` does not draw as one edit. Each was run with the same command on a detached checkout of the head:
- the coordinator's key fixed to `"pump_mode_unreadable_cool"`: `2 of 137 FEATURE CHECKS (ACTUATION SEAM) FAILED`;
- `text_key` without `.lower()`: `7 of 137 ... FAILED`;
- `text_key`'s fallback `"unknown"` changed to `"cool"`: `2 of 137 ... FAILED`;
- the coordinator's `{"hours": ...}` placeholders dropped to `{}`: at `bb6f63a9` this printed `ALL 137 ... PASSED` (the census left an unfilled `{hours}` unread). `686484fc` makes the census refuse an unfilled placeholder in every language, en included, and the mutant now gives `1 of 137 ... FAILED`.

## Null control

- **The base fails the census.** With the base's `custom_components/` restored (a worktree at `edae5184`, this head's `tests/features_actuation.py` copied in), `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` prints `5 of 137 FEATURE CHECKS (ACTUATION SEAM) FAILED`:
  - all three sites fail `every shipped language but en renders each mode's notice in its own words`, for example `('sv', 'Cooling')` and `('de', 'Cooling and hot water')`;
  - `pump_mode_unreadable` also fails `each language's notice differs between any two modes` and the en shared-sentence check (the base filled `"unknown"` for no reported mode).
  At the head: `ALL 137 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- **en is byte-identical.** A scratch dump appended to a copy of the census writes every site's rendered title and description, per mode and language. Run at the base and at the head, it compares the rendered text of each site and each row between the two ends:
  - en: 1 of 11 rows differs, `pump_mode_unreadable` with no mode reported, which reads `"Unknown"` where the base read `"unknown"`. That row is unreachable in production: `pump_signals.read` sets `MODE_SOURCE_EXPIRED` only in its `last_good is not None` arm, and `_check_pump_mode_expired` raises the issue only on that source. The other 10 en rows are byte-identical.
  - sv, the comparison's own control: 11 of 11 rows differ.
- **The issue ids are unchanged.** The existing cooling-repair pins in `tests/features.py` (`_cg_episode`, `_CG_ID = "pump_mode_cooling"`) and `tests/features_actuation.py` (`_CA_COOLING`, `_CA_KEPT`) read the issue id, and they pass unchanged.
- **Goldens.** Nothing the solver reads changed. The scoped gate's `tests/golden.py` and `tests/env_drift.py` results are in `## Figures`.

D12 combination matrix, over the axes this diff reaches. These are the cooling axis, the optional mode-entity sensor (present, absent, expired), the `no_cooling_circuit` option and the control surface, a writable select. Language is the axis this diff exists for:

| row | inputs | behaviour | check |
|---|---|---|---|
| Cooling, option off, heat asked | select `Cooling` | `pump_mode_cooling_cool`, each language's own text | census `pump_mode_cooling` |
| Cooling + DHW, option off, heat asked | select `Cooling + DHW` | `pump_mode_cooling_cooldhw` | census |
| Cooling, option on, select never takes the write | select `Cooling`, no ack | `pump_mode_cooling_kept_cool` at `ECHO_GRACE_S` | census `pump_mode_cooling_kept` |
| Cooling + DHW, option on, never takes it | select `Cooling + DHW` | `pump_mode_cooling_kept_cooldhw` | census |
| mode entity expired, last mode each of 5 | `MODE_SOURCE_EXPIRED` | `pump_mode_unreadable_<key>`, with `{hours}` filled | census `pump_mode_unreadable` |
| expired, last mode unrecognised | `FULL_CAPABILITY` | `pump_mode_unreadable_unknown` | census |
| expired, no mode ever reported | `None` | `pump_mode_unreadable_unknown` | census; `tests/features.py` D3-05 block |
| heating mode, heat asked (null control) | select `Heating` | no cooling repair | `tests/features.py` `_cg_no_episode` |
| no mode entity configured (null control) | slot unset | no repair | `tests/features.py` D3-05 fresh coordinator |
| cooling, option on, select takes the write (null control) | ack | no kept repair | `tests/features_actuation.py` E1/E2 |

Axes not reached, because no changed line reads them: buffer, secondary heat, mixing valve, DHW tank, emitters and zones.

## Figures

- **The class's seams.** Rule: `git grep -nE "(mode|live|last_good|capability)\.label\b" -- 'custom_components/heatpump_optimizer/*.py'`, which lists every reader of `ModeCapability.label`. It returns 13 lines at the base and 10 at the head. Each is dispositioned:
  - closed in this diff: `supply_hold.py:275` and `:314` (the brief's two sites), and `coordinator.py:5901` (`pump_mode_unreadable`);
  - logs, English by design: `coordinator.py:5885`, `:6278` and `:8739`, `supply_hold.py:256`, `:274` and `:321`, and `pump_signals.py:570`;
  - the diagnostics view, untranslated by Home Assistant: `pump_signals.py:350`;
  - alias matching, not text: `pump_mode.py:186`;
  - `sysid.py:1783`, the experiment's hold reason. It reaches `SystemIdentification.stand_down` (the published `SysIdResult.reason`) and no translated template. The press translates only `sysid.ARM_REFUSAL_KEYS` causes (#4219), and this one is not among them. The only `placeholders=` value fed by a reason or cause is `issues.py`'s `price_feed_stale`, which carries a feed's error and not a mode. The language of published English causes belongs to R11-D12-CAUSE-LANGUAGE-POLICY.
- **The census domain.** It covers 3 sites. Each site's modes come from `pump_mode.MODES`: 2 cooling modes for each cooling repair, and 5 modes plus `FULL_CAPABILITY` plus `None` for the unreadable one, so 11 rows. Each row is rendered in en plus `harness.TRANSLATED_LANGS` (5), so 66 rendered texts. The census asserts its own preconditions: 2 cooling modes, `len(MODES) + 2` unreadable rows, and sv and de shipped.
- **Ratchet.** `python3 tests/structure.py` printed `gain class_excess_loc 16941 (budget 16947, -6)`, `gain max_class_loc 7562 (7568, -6)` and `gain module_excess_loc 21572 (21578, -6)`. These were recorded with `--record` in `1a02b51e`, with the rows named in its commit message.
- **Architecture score.** `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` prints `Architecture score: dS +0.0000 NULL`.
- **Scoped gate.** `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 35 script(s) run, 6 scoped out`. `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` result: the run at `686484fc` exited 1 with `3 TEST SCRIPT(S) FAILED`, and each failure is repaired or accounted for:
  - `tests/entities.py` failed `tests/features.py keeps the freeze ...`: `seam: tests/features_actuation.py holds span "R11-SEAM-MODE-LABEL-SPLICE ...", whose home is tests/features_inputs.py`. Its `null control (copy)` failed with it, because that check reads the live refusals. The census named `pump_mode` and `pump_signals` (the inputs seam) as often as `supply_hold` and `pump_arbiter` (actuation), and `features_freeze.home` breaks a tie toward inputs. `5b8cd2d6` reads `pump_signals` through the coordinator. Re-run alone at `5b8cd2d6`: `ALL 3073 ENTITY CHECKS PASSED`; `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - `tests/doc_claims.py` failed the comment ratchet: the census's opening sentence ran over 40 words. `ab7d5147` splits it. Re-run alone: `ALL 473 checks PASSED`.
  - `tests/stress.py` failed `no scenario exceeds its own recorded cost by the budget factor` (`light_new/winter at 51.5x its reference vs its own budget 47.1x`). That run shared the box with this seat's concurrent `tests/entities.py` run, against the gate's "alone on the box" rule, and no solver code changed. Re-run alone at the head (`PYTHONPATH=tests/hastub python3 tests/stress.py`): `ALL 123 STRESS CHECKS PASSED`.
  - The other 32 scripts were `ok`, among them `tests/features.py`, `tests/features_actuation.py`, `tests/env_drift.py --all origin/main` (the golden comparison), `tests/structure.py` and `tests/typing_ruler.py`.
- **Kernels.** `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_actuation.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none`.
- **Vacuous probe.** `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)` prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0`.
- **At the merge head `bc18b174`** (origin/main `7f730058b1`, 2026-12-12T17:30Z): `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 35 script(s) run, 6 scoped out`; `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` exits 0 with `37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN` (`tests/stress.py` and `tests/harness_headers.py` alone on the box, both `ok`; `tests/doc_claims.py` and `tests/features_plan.py` `ok`). `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED -- 0 new unpinned site(s) against 7f730058b1...`, so `83a73d6c`'s pin covers the diff's one added site. `vacuous_probe.py --head HEAD` at `bc18b174` prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0`. The figures above this line were taken at `ab7d5147`/`686484fc`; `git diff d69241ac bc18b174 --stat -- $(git diff --name-only $(git merge-base origin/main HEAD)...HEAD)` lists 12 of the diff's 17 files that main's side of the merge also changed, all auto-merged; the scoped gate above re-ran `tests/features_actuation.py` and `tests/features.py` over the merged tree, and `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_actuation.py` at `bc18b174` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- **`tests / replay` at `e1e35997`** (job 150634274574): `2 of 206 replay checks FAILED`, both `cycle_cost` CPU budgets (`owner-2026-10-30-away.json`: `cpu_ratio 595.3 over its budget 589.7`, `loop_cpu_ratio 0.2169 over 0.2154`; `synthetic-dhw-only.json`: `loop_cpu_ratio 0.1672 over 0.1527`). `python3 tools/audit/seat/merge_train.py owed-reds` (run at this head, 22 names) does not print `tests / replay`, so the red is owed no `## Red checks` answer and blocks nothing (defect-root-cause.md, tvofi 2026-11-07); no solver or learner line is in the diff.

## Red checks

Reds of `CI code` run 48974004195 at `e1e35997`:

- `tests / closures` (job 150634274599): `UNDER-SCOPED: tests/features_actuation.py really reads 5 file(s) the committed closure does not list`, the five non-en catalogues under `translations/`, which the census reads and the closure recorded before this diff did not list. Repaired by `closures-autofix`'s `d69241ac` (`ci: re-record closures`), per ci-autofix.md. Cheaper detector: `prepr.sh`'s closures step (`derive_closures.sh --single`) sees it locally; this seat skips it under the owner's scoped-prepr ruling (`PREPR_SKIP_CLOSURES=1`), whose standing cost the ruling priced against the autofix lane; none further is owed.
- `tests / mutation` (job 150631969479): `MUTATION TABLE REFUSED -- 508 unpinned site(s) against 507 at the ratchet base dc0facbae7, 1 of them added by this diff`, the one being `ADDED UNPINNED custom_components/heatpump_optimizer/pump_mode.py:97 RETURN_DEL`. The `accuracy.py` lines in that log (`:384`, `:437` CMP_BOUND among them) are the job's listing of the base's 507 pre-existing unpinned sites, not survivors this diff adds: `git diff --name-only $(git merge-base origin/main HEAD)...HEAD | grep -c accuracy` prints `0`, against `17` files listed without the filter. Repaired by `mutation-autofix`'s `83a73d6c` (`ci: pin killed mutants`), which adds `tests/mutation_ledger/killed_by/pump_mode.py/ModeCapability.text_key.RETURN_DEL.ac561522.json`. Cheaper detector: `prepr.sh`'s unpinned-sites step predicted it before the push, at no standing cost beyond every `prepr.sh` run; none further is owed.

## Unpinned sites

- custom_components/heatpump_optimizer/pump_mode.py:97 RETURN_DEL: killed by `tests/features_actuation.py` (`## Mutation proof`), pinned by `mutation-autofix` at `83a73d6c`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


