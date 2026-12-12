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

## Red checks

- `tests / mutation` (predicted by `prepr.sh`'s `ci predict` as `PREDICT tests / mutation ADDED UNPINNED custom_components/heatpump_optimizer/pump_mode.py:97 RETURN_DEL`): the diff adds `ModeCapability.text_key`'s return. It has no ledger pin yet, and the mutation ratchet refuses an added unpinned site. `tests/features_actuation.py` kills that mutant (`## Mutation proof`, `PROOF ... pump_mode.py:97 RETURN_DEL`), so `mutation-autofix`, whose lane is `custom_components/`, writes its pin (ci-autofix.md). Cheaper detector: `prepr.sh`'s unpinned-sites step predicted the red locally before the push, and its standing cost is already part of every `prepr.sh` run. None further is owed.

## Unpinned sites

- custom_components/heatpump_optimizer/pump_mode.py:97 RETURN_DEL: killed by `tests/features_actuation.py` (`## Mutation proof`), and pinned by `mutation-autofix`, whose lane mutates `custom_components/`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
