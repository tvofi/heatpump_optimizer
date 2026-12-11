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

`52f3a06334ad16c012265bbb35815809b1361f2c` merges origin/main `fdb191b008458b883db67c305ad4d21565e58e38` (committed `2026-12-11T00:08:10Z`; stamped against origin/main `d1adf2a413` at `2026-12-11T07:20Z`, with which `git merge-tree --write-tree origin/main HEAD` reports no conflict) into `cae746540a154ce276f91dabc91ffb5ffab1fe7e`. That is the remerge4 handoff below: the live head `e74c6de43b1e0db0f140b0c347f727b81b4da055` merged with main `faedc1c7cf`, plus the da/fi/nb semantic repair. That merge is automatic, with no hand-resolved hunk; the claimnotes and ledgermerge drivers ran. The delta reviewer reads `cae74654`'s hand-resolved hunks below and the automatic merge `52f3a063`.
- Why `cae74654` and not the live head: merging origin/main `fdb191b0` straight into `e74c6de4` conflicts in `tests/features_model.py`, where both sides append a section at the same place. It would also leave main's `da.json`, `fi.json` and `nb.json` without the nine `system_identification_not_armed_<key>` messages, the semantic conflict `cae74654` already repairs. Building on it keeps that repair and its census change rather than re-deriving them. `git merge-base --is-ancestor e74c6de4 cae74654` holds, so the head is a fast-forward of the live head.
- `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt`: `git diff origin/main HEAD -- tests/golden/` prints nothing, so this PR claims nothing.
- `tests/structure_budgets.json`: every cap is at or below main's (`class_excess_loc` 16932 vs 16963, `module_excess_loc` 21527 vs 21538, `max_method_loc` 361 vs 373; others equal). `python3 tests/structure.py` at `52f3a063` prints `STRUCTURE RATCHET PASSED` (rc 0).
- `GATE_SCOPE=auto ./tests/run.sh` at `52f3a063`: `MODE: SCOPED -- 30 script(s) run, 11 scoped out`, `2 TEST SCRIPT(S) FAILED`, both inherited: `tests/entities.py` (`## Red checks`, `tests / fast (3.14)`), and `tests/golden.py` under the gate's `GOLDEN_MODE=strict`, which prints `55 of 56 GOLDEN SCENARIOS CHANGED`. `GOLDEN_MODE=strict python3 tests/golden.py` at origin/main `fdb191b008` prints the same `55 of 56 GOLDEN SCENARIOS CHANGED` in this environment, so the drift is this container's BLAS build, not the diff; `tests/env_drift.py origin/main` and `--claims-only` are `ok`. Every other selected script is `ok`, `tests/features_model.py` and `tests/features.py` included.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`. The round's `vacuous_probe.py --head HEAD` prints `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.

remerge4 (`cae74654`):

`cae746540a154ce276f91dabc91ffb5ffab1fe7e` merges origin/main `faedc1c7cf8d660f5900faee71f22c4015e18f80` (committed `2026-12-10T23:25:13Z`) into the previous head `e74c6de43b1e0db0f140b0c347f727b81b4da055` (merge `031df004c4`), which GitHub read `DIRTY`, then repairs one semantic conflict (`cae74654`). Hand-resolved hunks, for the delta reviewer:
- `tests/features_model.py` (content conflict): both sides appended a section at the same place, this PR the refusal census (`R11-SEAM-REASON-TEXT-SPLICE`) and main `The DHW planner prices the coil at the published plan's wood`; both are kept, this PR's first, unchanged. No module-level name is defined by both sections.
- `custom_components/heatpump_optimizer/translations/da.json`, `fi.json`, `nb.json` (semantic conflict, no textual one): main added these catalogues carrying `system_identification_not_armed` with the `{reason}` splice this PR removes, and none of its nine `system_identification_not_armed_<key>` messages. Unrepaired, the merge failed `tests/features.py` (`every raised exception key exists in strings.json and every translation`; `each exception message names exactly the placeholders its raise passes`) and `tests/entities.py` (`da.json/fi.json/nb.json has exactly strings.json's keys`). Each file now carries the nine keys, translated, in the old key's place; no other line moved.
- `tests/features_model.py`, the census's language set: it read the literal `("en", "sv", "de")`, so it passed on the merge `031df004` that left three catalogues with no keyed message. It now reads every `translations/*.json` but en from the directory and asserts sv and de are among them. Null control: this census run on `031df004`'s catalogues prints `FAIL every shipped language but en renders each refusal's cause ... [('da', 'running', ['<no key>']), ...]` (`1 of 170 FEATURE CHECKS (MODEL SEAM) FAILED`), and at `cae74654` `ALL 170 FEATURE CHECKS (MODEL SEAM) PASSED`. It also refused this seat's first draft of the da and nb text for the English words `flow` and `minimum`, reworded before the commit.
- `tests/structure_budgets.json` and `tests/closures.json` merged with no conflict, through the `ledgermerge` driver. Every cap is at or below both sides' (`class_excess_loc` 16932, `module_excess_loc` 21527, `max_class_loc` 7568, `max_method_loc` 361), and `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.

Earlier heads:

`c20620060ce0824211cc92c8e70f0f1ab8b214ed` merges the authored code head `8ffbcd8140d655e724015a0ae6f7b44b9cbc0a86` and then merges origin/main `b35557330c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`8ffbcd8140d655e724015a0ae6f7b44b9cbc0a86`, measured on merge base `2ebc53eb34cc58fa336d21eba1bacce5fcd34176` (origin/main at `2ebc53eb34cc58fa336d21eba1bacce5fcd34176`, `2026-12-10T18:52:52Z`). It merges main `2ebc53eb34` into the previous head `2ffe0316a9d65805036acb4342d240f92615c630`, which GitHub read `DIRTY`, then pins two killed sites.
- `tests/features_model.py` (content conflict): both sides appended a section at the file's end, this PR the refusal census and main `R11-OWNER-FLOW-METER-HEAT-P2`; both are kept. `env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 162 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/structure_budgets.json` (GitHub's conflict; the `ledgermerge` driver resolved it): every cap is at or below main's. Three sit above this PR's own pre-merge cap because main's code grew them, so the lower of the two cannot hold: `class_excess_loc` 16971 (PR 16942, main 17002), `module_excess_loc` 21557 (PR 21505, main 21568), `seam_cut_total` 415 (PR 414, main 415). `python3 tests/structure.py` measures exactly these values and prints `STRUCTURE RATCHET PASSED`.
- Main's merge moved `sysid.py`'s lines (+11 from `ArmCause`, +24 from `arm_refusal`). The mutation proof, the typing probes and the hand mutants below were re-run at the merged head. `tests/closures.json` merged cleanly, and its delta from main is this PR's own.

## Mutation proof

Each line below is a `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd '<check>'` `PROOF` line. Two checks are used:
- The `sysid.py` mutants use `env PYTHONPATH=tests/hastub python3 tests/features_model.py`, whose last span is the refusal census.
- The `button.py` mutants use `env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude "exec(open('<P>').read())" '# D10-s1-02: a refused or failed press raises to the caller' '# F1.4 (round 9) extends the RC2 block'`, the press block of `tests/features.py`. `<P>` is that block's prelude, written by `features_block.py --emit-prelude <P> <start> <end>` on the same tree.

```
PROOF custom_components/heatpump_optimizer/sysid.py:1395 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1437 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1439 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1447 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1451 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1458 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1460 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2830 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1395 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1437 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1439 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1447 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1451 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1458 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1460 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2830 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:664 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:664 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1373 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1376 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2848 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2850 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1342 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1354 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1355 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1359 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1371 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:1372 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sysid.py:2849 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/button.py:182 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/button.py:183 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/button.py:179 STMT_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
```

`arm_refusal`'s predicate (`isinstance(reason, ArmCause) and reason.key in ARM_REFUSAL_KEYS`, `sysid.py:2850` at the merged head), mutated by hand in a `git archive HEAD` copy and run under `env PYTHONPATH=tests/hastub python3 tests/features_model.py`:
- With ` and reason.key in ARM_REFUSAL_KEYS` deleted: rc=1, `1 of 162 FEATURE CHECKS (MODEL SEAM) FAILED` on `the refusal predicate's domain` (`converged` answers `converged`).
- With `and` changed to `or` (the ledger's `sysid.py:2850 BOOLOP`): rc=1, `AttributeError: 'str' object has no attribute 'key'` (the domain check's plain string).
- Line 2850 replaced by `pass` (`RETURN_DEL`) is the probe's `PROOF` line above.

Lines no behavioural check kills, all annotation-only:
- The typing job kills four of them. Each probe with `--cmd '/opt/hpo/venv-ha/bin/python tests/typing_ruler.py --mypy'` prints `VACUOUS ... rule A: killed by tests/typing_ruler.py, none of which the diff added or changed`. They are `sysid.py:1367 STMT_DEL` and `sysid.py:1368 STMT_DEL` (`ArmCause`'s `key: str` and `values: dict[str, str]`), and `sysid.py:1443 LINE_REVERT` and `sysid.py:2836 LINE_REVERT` (`_fit_waits` and `arm_refusal` returning `str | None`).
- `coordinator.py:10797 LINE_REVERT` (`arm_system_identification -> str | None`) survives the same typing probe: `SURVIVED ... not killed`. It is a return annotation with no runtime effect. It is kept because `sysid.ArmCause | None` is the type the press reads `.key` from.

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
- **Scoped gate, at the merge commit `65f21fc83d` (the pin commit after it adds ledger files only).** `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 30 script(s) run, 11 scoped out`. `GATE_SCOPE=auto ./tests/run.sh` exits 1 with `1 TEST SCRIPT(S) FAILED`, `tests/golden.py`, the only `FAILED` line; the other 29 report `ok`. `GOLDEN_MODE=drift python3 tests/golden.py` (fixer.md step 5) on the same tree exits 0: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE`. The gate's golden lane compares exactly, which this non-canonical BLAS build cannot reproduce (CLAUDE.md rule 3).
- **The feature-script freeze.** `tests/features.py` is 106383 lines (`wc -l`), the `lines` its manifest records. `python3 dev/audit/harnesses/features_freeze.py` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. Null control: the cut that kept the census in `tests/features.py` (106497 lines) read `5 of 2926 ENTITY CHECKS FAILED`, all on the freeze.
- **Ratchet.** `python3 tests/structure.py` first read `FAIL module_excess_loc 21526 > 21479 (+47)`. This was paid, not raised:
  - The cause table and `ArmCause` were compacted, to `+36`.
  - The spent history in `sysid.py`'s comments was rewritten to what the code does now and the measurement that justifies it: `DEFAULT_MAX_EXCURSION_C`, `slab_mode_identifiability`, `slab_mode_one_state_identifiability`, `armable`, the `identify` HARNESS-ONLY note, D2-07, D7-02, and the cadence-gap branch of `identify_slab`.
  - The result is `module_excess_loc 21468`, `class_excess_loc 16929 -> 16898` and `max_method_loc 373 -> 361` (`identify`). These are recorded with `--record`, and the rows that moved are named in the commit message.
- **Typing.** `/opt/hpo/venv-ha/bin/python tests/typing_ruler.py --mypy` gives `ALL 9 typing-ruler checks PASSED` (`errors did not grow`).
- **Architecture score.** `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` prints `Architecture score: dS +0.0000 NULL`.

## Red checks

- `tests / fast (3.14)` (predicted, `tests/entities.py` at `52f3a063`, run locally in the scoped gate): `4 of 3073 ENTITY CHECKS FAILED`, all one cause: `tests/features.py keeps the freeze ... [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records` and the three null controls that re-run that freeze check. Inherited from main: `git show origin/main:tests/features.py | wc -l` prints 106245 at `fdb191b008` and at `d1adf2a413`, against the manifest's `lines` 106244. This PR's `tests/features.py` delta from main is 6 lines added and 6 removed (`git diff origin/main HEAD --stat -- tests/features.py`), so it neither causes nor moves the excess. Hotfix #4238 (`R11-HOTFIX-FEATURES-FREEZE`, open at `c8d14f4b`) repairs it on main. No line is cut here to fit. Cheaper detector: the same freeze check in the scoped gate of the main-side PR that grew the file; the repair is #4238's.
- `tests / mutation` at `2ffe0316` (job 149122703088): `MUTATION TABLE REFUSED -- 605 unpinned site(s) against 603 at the ratchet base 6ece58f, 2 of them added by this diff`, the two being `sysid.py:2826 BOOLOP` and `RETURN_DEL` (`sysid.py:2850` at this head). Repaired at this head: `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: 2 pinned, 0 left unpinned`, committed in `8ffbcd81`. Cheaper detector: `prepr.sh`'s unpinned-sites step predicted it locally before the push; no further one is owed, and that step's standing cost is already part of every `prepr.sh` run.
- `governance / policy-docs` at `2ffe0316` (job 149122703108): `field_coverage.mjs` printed `REFUSED  ruleset: the live main-protect-checks ruleset object, unperturbed, is already red, so nothing is measured` and `FIELD COVERAGE REFUSED`. Every other arm read `blind=0 dead=0`. The refusal reads the live repository ruleset, not this diff (no file this PR changes is a ruleset input), so it is red on any head while that ruleset is red. Cheaper detector: none exists in a pull request's reach; the ruleset is the orchestrator's to repair, and this PR changes nothing it reads.
- `tests / closures` at `95597f0a` (job 149044706481): `UNDER-SCOPED: tests/features_model.py really reads 3 file(s) the committed closure does not list`, the census's reads of `translations/en.json`, `sv.json` and `de.json`. closures-autofix recorded them, and that is this PR's `tests/closures.json` delta (green at `2ffe0316`, job 149130375785). Cheaper detector: `ci_predict.py`'s `UNDER-SCOPED` prediction in `prepr.sh`; it runs only where closures run, and this environment's prepr runs with `PREPR_SKIP_CLOSURES=1` by the owner's ruling, so the autofix lane is the detector the ruling chose.
- `gate` at `2ffe0316` (job 149209990049): a deferral to the code run at that head, as at `f6138b17`, not a check of this diff.

## Unpinned sites`. `mutation_table.py --pin-killed` pinned the 3 sites its drivers reach. Its span-level drive does not reach the new `tests/features_model.py` span until `tests/closures.json` records it. Both remaining mutants are killed by that span (`## Mutation proof`), and `mutation-autofix` writes their pins once the closures re-derive.
- Cheaper detector: none further is owed. `prepr.sh`'s unpinned-sites step predicted the red locally, before the push. That step is the cheap detector, and its standing cost is already part of every `prepr.sh` run.
- `gate` at `f6138b17`: job 148866533523 printed `FAIL run(s) [...] at this head are still being judged; their gate decides`: a deferral to the code run at this head, not a check of this diff; job 148872494960 printed `FAIL run(s) [...] at this head are still being judged; their gate decides`: a deferral to the code run at this head, not a check of this diff.

## Unpinned sites

none: `python3 tests/mutation_table.py --pin-killed --base origin/main` at the merged head prints `PIN KILLED: 2 pinned, 0 left unpinned` (`sysid.py:2850 BOOLOP` and `RETURN_DEL`, committed in `8ffbcd81`).

## Forward-carry

none

## Friction

- ci-autofix.md: cost: at the pre-merge head `mutation_table.py --pin-killed` reported `sysid.py:2826 BOOLOP` and `RETURN_DEL` as `lives`; at the merged head it pins both (now `sysid.py:2850`, `PIN KILLED: 2 pinned, 0 left unpinned`), so the step that read reach from `tests/closures.json` no longer leaves them. Carry: dismissed: resolved at this head by the pins in `8ffbcd81`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



