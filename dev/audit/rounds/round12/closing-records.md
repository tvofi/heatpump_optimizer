# Round 12: records owed at the close

Read on 30 December at main `dfbf802919` and roster `073e388475`. Each section answers one row that the group proof (`probe/pre-t-m4-group-proof` at `7651dde83c`) left to the last records merge.

## 1. The second question of the peak tariff (R12-SIMPLIFY-P10)

The plan would take the tie blend (M31, `tariff.py` `_tie_blend`) out of the score and keep the smooth descents (M32, `_descent_topk_sum`, `peak_cost_smooth`). Its rule: if the exact bill rises by 0.5 % or more, the blend stays and M32 is asked again. The bill rose by 0.95 % on the mean of the proof rows (`dev/audit/harnesses/r12_simplify_p10_exact_bill.py`), so the blend stays.

**M32, asked again: it stays too.** The question is what the plans lose when M32 goes and the blend stays. That arm had been measured, as `descent_plateau`, 14 rows with four price draws each on the exact bill (`logs/exact_score.txt` at `audit/r12-special-cases-judge`):

| Row | Bill without M32 | Lowest and highest draw |
|---|---:|---|
| `winter_two_zone_dhw+tariff_cycle` | +2.40 % | +0.77, +4.57 |
| `extreme_prices+tariff_cycle` | +0.89 % | +0.43, +1.65 |
| `winter_single_dhw+tariff_cycle` | +0.57 % | -0.01, +1.06 |
| `shoulder_two_zone+tariff_cycle` | +0.09 % | -2.06, +2.41 |
| the other ten | 0.00 % | 0.00, 0.00 |

The mean is +0.28 %, the median 0. No row gets cheaper on its mean, and two get dearer in every draw. The P10 harness has the same arm under the name `blend` and notes +2.2 % on the first row.

Limits: four draws, not the ten the plan asked of M31; the figures are from the audit's tree and were not measured again on this `main`. An earlier table of the same audit (`audit/r12-special-cases-a1`, `SUMMARY.md`) reads -0.02 % for this arm, but on the objective and not on the bill.

## 2. The wording of #4932

The review of the released-faults record asked that a sentence with 135 minutes per merge name both of its bases, 313 and 167 minutes, or go. No such sentence is on `main`, in the issue or in its two comments. The record that landed, `dev/audit/rca/R12-released-heat-defects.md`, states both: 313 minutes as the repair time of #3640, and at least 167 minutes for this defect, 0.8 x 167 = 134. Nothing is owed. The issue stays open for the repair itself.

## 3. The texts that share a file with #4972

#4972 replaced the pump arbiter's power loop. Twenty-six text findings share a file with it, and the rule was that a sentence whose subject the change touches is written anew in the same pull request. Its body names none of them. All 26 were read in the finders' reports:

- 25 cite no sentence about the loop, its window, the start hold, the low limit or the level of a split step. Nothing was owed for them: `D5-s4-03`, `-04`, `-06`, `-11`, `-13`, `-14`, `-15`, `-18`; `D5-s5-03`, `-13`, `-14`; `D5-s7-01`; `D5-s8-05`; `D5-s9-01`, `-02`, `-03`; `D6-s4-01`; `D6-s5-14`; `D6-s6-08`, `-12`, `-13`, `-14`; `D6-s8-01`; `D6-s9-01`; `D6-s11-14`.
- `D6-s10-01` counts Finnish sentences without quoting them, so which one it meant cannot be read. Its behaviour half, a start hold that wrote 35 under a low limit of 45, is repaired (`07530ed6f9`). #4972 rewrote the help text of the loop in `strings.json` and all six translation files.
- No text in the integration, `docs/` or `README.md` names a part of the old law (rate per minute, stop gap, sampling).

The ten issues on the same list were not read one by one. #4376, #4519, #4522 and #4532 are closed; #4387, #4388, #4389, #4393, #4394 and #4527 are open with their text groups.

## 4. What each platform loads

Read from the tree. A dash means that the tree does not say.

| Platform | Entry | Rules | Hooks | Skills |
|---|---|---|---|---|
| Claude Code | `CLAUDE.md` | `.claude/rules/*.md`, by their `paths:` | `.claude/settings.json` with `.claude/hooks/` | `.claude/skills/` |
| Cursor | - | `.cursor/rules/*.mdc`, every one with `alwaysApply: true` | - | - |
| Antigravity | `AGENTS.md`, which points at `CLAUDE.md` | `.agents/skills/policy-rules/SKILL.md`, an index; the rule is opened when its path matches | `.agents/hooks.json`, through `tools/policy/agy_hook_bridge.py` | `.agents/skills/` |
| Codex, ZCode | `AGENTS.md`, which points at `CLAUDE.md` | none of their own | - | - |

One source feeds them. `tools/policy/rules_sync.mjs` writes the rule files of all three platforms and Antigravity's hooks and skills from `dev/governance/rules/`, `.claude/settings.json` and `tools/policy/platform_antigravity.md`; `--check` refuses a hand edit and an orphan. `tools/audit/seat/agy_sync_from_claude.py` makes Antigravity's plugin files outside the repository; its own `--check` refuses drift.

## 5. The playbook, walked dry twice

Two fresh haiku seats followed only `dev/audit/README.md` and the files it names, one as round 13, one as an invented round 20: "Round start" and phases 1 to 4. **Both list the same nine steps in the same order**, and neither found a round number, version, date or issue number in the text. Every file and tool that the text names exists.

Where the text alone did not let them act:

| Step | What is missing | Stuck |
|---|---|---|
| Evaluation | how the evaluator is started | round 20 |
| Proposals | what `$HPO_STATE_DIR` is; only the scripts hold its default (`tools/pr/prepr.sh`) | both |
| Phase 1 | where the last round's final state comment is found | both |
| Phase 2 | how the baseline is pinned and where it is recorded | both |
| Phase 3 | the path of the round's judge record | both |
| Phase 4 | the names of the plan branch and of the projection record | both |

Round 13's seat also called the evaluation step circular, because `check_scopes.py --round` refuses until `EVALUATION.json` exists. It is not: the step writes the file and then checks it.

## 6. Carried to round 13

The receiver of the first two is `R12-TEXT-verify-dev`, which is open and stands after the stamp; `R12-CLASS-CLOSE-GOV` is `carries-open` and takes no new carry. The lead enters them in the roster.

- **Playbook**: say the six missing things of section 5 in `dev/audit/README.md`. It is policy text, which the owner reads before it merges.
- **Round numbers in policy pages**: `brief_lint.mjs` refuses one in the playbook only; a page like `architect-planner.md` still passes. It needs a change to the linter and is not built here.
- **Policy home for three rules** (no git stash, no killing by name pattern, commit author from the environment) and the six standing rulings that were to be promoted: policy text, for the owner.
