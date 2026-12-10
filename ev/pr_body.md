R11-SEAM-REASON-TEXT-SPLICE, part 1 of 1: a refused system-identification press now states its cause in the user's language. Before this change, `system_identification_not_armed` filled `{reason}` with `sysid.arm_refusal`'s English text, so sv and de users read an English fragment (roster carry 0, item 311a3f2d).

- `sysid.ArmCause` is a `str` whose value is the English text the published result and the log already carry. It also holds a `key` and the `values` that text was formatted from. `_ARM_CAUSE_TEXT` is the one table of English parts. `armable`'s two composite refusals (a refused fit, plus why the probe cannot run instead) are built from those parts, one key per pair. `_fit_waits`, `_probe_waits`, `_sweep_armable`, `slab_mode_identifiability` and `arm_refusal` return `ArmCause` where they returned bare English.
- `ARM_REFUSAL_KEYS` lists the nine causes `arm_refusal` can answer. Each is its own catalogue key, `system_identification_not_armed_<key>`, in `strings.json`, en, sv and de. The press (`SystemIdentificationButton.async_press`) raises the cause's key with the cause's own values as placeholders. This is the mechanism `services._windows_refused` already uses for `DHWWindowError.reason` (#3798), and `tests/entities.py`'s keyed-fallback rule (`_ut_keys`) reads the f-string key as every catalogue key it can name.
- `arm_refusal` answers a published cause only when the cause is one the press can translate. A part of a composite, a plain or an empty string answers `cannot_arm`.
- `ARM_REFUSED_DISABLED` is `ArmCause("disabled")`. It equals the old `"disabled"` string, so the press still routes it to `system_identification_disabled`.

Alternatives and why they lost:
- Translating `{reason}` server-side, with `async_get_translations` on `hass.config.language`: this adds a second translation path beside Home Assistant's exception translation, which already renders per key.
- Parsing the English text back into a key: this is fragile, and the wording would become an API.
- Changing `armable`'s return type to a separate cause object: the English `why` is also the armed kind's published reason, and the `armable` rows in `tests/features.py` and `tests/features_actuation.py` read it as text. A `str` subclass keeps every existing reader as it is (null control below).
- A new module for `ArmCause`: the causes are `sysid`'s own words, and a split would only move `module_excess_loc`. The lines were paid inside `sysid.py` instead (`## Figures`).

## Head

`f6138b17fa03dc6ac94b87d711cf28dccc5cca0a` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4219.md`. The authored code head is `1553fa565ba50d6e081f83b59c40c07e40f60521`.

`2e2559c3a20a9e960a0963f9fc37370dfda39ef0` merges origin/main `025e1231ea` into the authored code head `1553fa565ba50d6e081f83b59c40c07e40f60521` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`1553fa565ba50d6e081f83b59c40c07e40f60521`, measured on merge base `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab` (origin/main at `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`, `2026-12-10T01:35:06Z`).

## Mutation proof

Each line below is a `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd '<check>'` `PROOF` line. Two checks are used:
- The `sysid.py` mutants use `env PYTHONPATH=tests/hastub python3 tests/features_model.py`, whose last span is the refusal census.
- The `button.py` mutants use `env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude "exec(open('<P>').read())" '# D10-s1-02: a refused or failed press raises to the caller' '# F1.4 (round 9) extends the RC2 block'`, the press block of `tests/features.py`. `<P>` is that block's prelude, written by `features_block.py --emit-prelude <P> <start> <end>` on the same tree.

```
PROOF custom_components/heatpump_optimizer/sysid.py:1384 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1426 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1428 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1436 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1440 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1447 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1449 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2806 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1384 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1426 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1428 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1436 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1440 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1447 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1449 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2806 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:658 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:658 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1362 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1365 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2824 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2826 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1331 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1343 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1344 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1348 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1360 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1361 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2825 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/button.py:182 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/button.py:183 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/button.py:179 STMT_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
```

`arm_refusal`'s predicate (`isinstance(reason, ArmCause) and reason.key in ARM_REFUSAL_KEYS`), mutated by hand and run under `tests/features_model.py`:
- With ` and reason.key in ARM_REFUSAL_KEYS` deleted: rc=1, `FAIL the refusal predicate's domain: ...` (`converged` answers `converged`).
- With `and` changed to `or` (the ledger's `sysid.py:2826 BOOLOP`): rc=1, `AttributeError: 'str' object has no attribute 'key'` (the domain check's plain string).
- With line 2826 replaced by `pass` (the ledger's `sysid.py:2826 RETURN_DEL`): rc=1, `4 of 97 FEATURE CHECKS (MODEL SEAM) FAILED`.

Lines no behavioural check kills, all annotation-only:
- The typing job kills four of them. Each probe with `--cmd '/opt/hpo/venv-ha/bin/python tests/typing_ruler.py --mypy'` prints `VACUOUS ... rule A: killed by tests/typing_ruler.py, none of which the diff added or changed`. They are `sysid.py:1356 STMT_DEL` and `sysid.py:1357 STMT_DEL` (`ArmCause`'s `key: str` and `values: dict[str, str]`), and `sysid.py:1432 LINE_REVERT` and `sysid.py:2812 LINE_REVERT` (`_fit_waits` and `arm_refusal` returning `str | None`).
- `coordinator.py:10788 LINE_REVERT` (`arm_system_identification -> str | None`) survives the same typing probe: `SURVIVED ... not killed`. It is a return annotation with no runtime effect. It is kept because `sysid.ArmCause | None` is the type the press reads `.key` from.

## Null control

- **The base.** With the base's `custom_components/` restored under this head's tests, `env PYTHONPATH=tests/hastub python3 tests/features_model.py` exits 1. It reads `FAIL every cause arm_refusal answers is reached from real inputs, ...` (every cause's key is `None`), then stops at `AttributeError: module 'heatpump_optimizer.sysid' has no attribute '_ARM_CAUSE_TEXT'`. An earlier cut of the same census, run alone through `features_block.py` before the domain check existed, gave `3 of 4 FEATURES BLOCK FAILED`. Its copy check passed at both ends: it pins `ArmCause`'s `str` contract, not the defect.
- **en is unchanged.** The check `null control: each cause's en message is exactly the English the press spliced into {reason}` renders all nine en messages and compares each to `"System identification was not armed for E: " + <the text arm_refusal returned at the base>`.
- **The English text is unchanged everywhere it was read.** `armable`, the published `SysIdResult.reason` and the log carry the same string, so the existing pins that compare those texts verbatim pass unchanged: `tests/features.py`'s `_cp_armable` rows and `'already armed or running'`, and `tests/features_actuation.py`'s `_sw_` rows.
- **Goldens.** `GOLDEN_MODE=drift python3 tests/golden.py` prints every scenario byte-identical to origin/main.

D12 combination matrix, over the axes this diff reaches. A refusal's cause depends on whether the install can run the ceiling probe (a flow set-point it writes, plus metered power, `ceiling_probe_install`), the slab constants, the power band, the house learner's convergence and the experiment clocks. The census drives each of these from real inputs:

| row | inputs | cause | check |
|---|---|---|---|
| experiment already armed | probe install, armed first | `running` | census |
| sweep, no probe install | `sweep=True`, no flow set-point | `sweep_no_flow` | census |
| sweep, one-level band | probe install, min = max power | `sweep_narrow` | census |
| slab constants unset | `slab_heat_transfer=0`, unconverged | `slab_unconfigured` | census |
| converged, no probe install | 482 samples | `converged_no_flow` | census |
| fit ran 3 d ago, no probe install | 150 samples | `fit_recent_no_flow` | census, and the press (`_rc2_sysid_recent`, placeholders pinned) |
| converged, probe ran 1 d ago | probe install, learned top | `converged_probe_recent` | census |
| fit and probe both on their clocks | probe install | `fit_recent_probe_recent` | census |
| refusal with no published cause | `arm` refused silently | `cannot_arm` | census |
| switch off | `system_identification_enabled=False` | `disabled` (its own key) | census and the press |
| armed (null control) | probe install, empty store | `None` | census (`_rts_running_armed`) and the press (`_rc2_on`) |

Axes not reached, because no changed line reads them: buffer, secondary heat, mixing valve, DHW, emitters beyond the slab pair, zones and cooling. The cause depends on none of these, and the census's inputs leave them at their defaults.

## Figures

- **The class's seams.** Rule: `git grep -n "translation_placeholders=" -- custom_components/heatpump_optimizer/button.py`. It finds 5 keyed raises at both the base and the head. Four (`:125`, `:133`, `:176`, `:277`) fill only `entry_ids`. The fifth (`:183`) is the splice this diff closes. At the head it fills `entry_ids` and the cause's `values`, which are numbers formatted by `sysid` (`fit_days`, `fit_min_days`, `probe_days`, `probe_min_days`), never English.
- **The causes.** Rule: `sysid.ARM_REFUSAL_KEYS`, 9 keys. The census asserts that it reached each from real inputs (precondition check). The predicate's domain: every key in `sysid._ARM_CAUSE_TEXT` (13), plus a plain and an empty string, makes 15 inputs. These are driven through `arm_refusal`.
- **Scoped gate.** `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`.
  - Each script in `scope.run` was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift` at `7cb91653c1228dfd66d40e23d325e9f53e6c2a5b`. All exit 0 except `tests/guard_pins.py`, which also exits 1 at the merge base with the same `KeyError: 'Buffer tank: 35 L'` (same command, base worktree).
  - `tests/features.py` passed in full (`ALL 6466 FEATURE CHECKS PASSED`) at the cut before the census moved. At `7cb91653c1228dfd66d40e23d325e9f53e6c2a5b` its two edited blocks pass under `features_block.py`: `exception translations (D10-17, #217)` with `ALL 33`, and the press with `ALL 4`.
  - The commits after `7cb91653c1228dfd66d40e23d325e9f53e6c2a5b` touch only `tests/mutation_ledger/`, and the scope they derive is the same 29 scripts. `tests/entities.py`, `tests/structure.py`, `tests/doc_claims.py` and `tests/features_model.py` were re-run at the head (each exits 0).
- **The feature-script freeze.** `tests/features.py` is 106383 lines (`wc -l`), the `lines` its manifest records. `python3 dev/audit/harnesses/features_freeze.py` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. Null control: the cut that kept the census in `tests/features.py` (106497 lines) read `5 of 2926 ENTITY CHECKS FAILED`, all on the freeze.
- **Ratchet.** `python3 tests/structure.py` first read `FAIL module_excess_loc 21526 > 21479 (+47)`. This was paid, not raised:
  - The cause table and `ArmCause` were compacted, to `+36`.
  - The spent history in `sysid.py`'s comments was rewritten to what the code does now and the measurement that justifies it: `DEFAULT_MAX_EXCURSION_C`, `slab_mode_identifiability`, `slab_mode_one_state_identifiability`, `armable`, the `identify` HARNESS-ONLY note, D2-07, D7-02, and the cadence-gap branch of `identify_slab`.
  - The result is `module_excess_loc 21468`, `class_excess_loc 16929 -> 16898` and `max_method_loc 373 -> 361` (`identify`). These are recorded with `--record`, and the rows that moved are named in the commit message.
- **Typing.** `/opt/hpo/venv-ha/bin/python tests/typing_ruler.py --mypy` gives `ALL 9 typing-ruler checks PASSED` (`errors did not grow`).
- **Architecture score.** `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` prints `Architecture score: dS +0.0000 NULL`.

## Red checks

- `tests / mutation` is predicted red by `prepr.sh` step 7d: 2 `ADDED UNPINNED` sites remain, listed under `## Unpinned sites`. `mutation_table.py --pin-killed` pinned the 3 sites its drivers reach. Its span-level drive does not reach the new `tests/features_model.py` span until `tests/closures.json` records it. Both remaining mutants are killed by that span (`## Mutation proof`), and `mutation-autofix` writes their pins once the closures re-derive.
- Cheaper detector: none further is owed. `prepr.sh`'s unpinned-sites step predicted the red locally, before the push. That step is the cheap detector, and its standing cost is already part of every `prepr.sh` run.

## Unpinned sites

- `custom_components/heatpump_optimizer/sysid.py:2826 BOOLOP` (`and` changed to `or` in `arm_refusal`'s predicate): killed by `tests/features_model.py` (rc=1, by hand), and pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/sysid.py:2826 RETURN_DEL`: `PROOF ... killed by tests/features_model.py` (`## Mutation proof`), and pinned by `mutation-autofix`.

## Forward-carry

none

## Friction

- ci-autofix.md: cost: `mutation_table.py --pin-killed` reported `sysid.py:2826 BOOLOP` and `RETURN_DEL` as `lives` while `tests/features_model.py` kills both by hand, because its span drive reads reach from `tests/closures.json`, which does not yet record a new seam span. Carry: dismissed: closures-autofix re-derives the reach on the pull request, after which mutation-autofix pins both

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

