Closes #4599
Closes #4600
Closes #4601
Closes #4602
Closes #4603
Closes #4642
Closes #4643

Round 12 group `R12-GOV-policy-dedup` (ADR-R12-017). Each mandate stays in its owning file and the other files cite it; decisions 0007, 0013 and 0018 describe the live tree and rulesets; seven `dev/programme/RULINGS.md` entries that policy now states move to `## Superseded, spent or expired`; `.claude/hooks/stop-selfcheck.sh` and `.claude/hooks/pre-edit.sh` cover the paths they missed.

**What a seat must do differently: nothing in the prose; two hooks now act where they were silent.** A hand edit of `.claude/rules/**` (generated) is refused by `pre-edit.sh`; edit `dev/governance/rules/` and run `node tools/policy/rules_sync.mjs`. A turn that changed `AGENTS.md` or `dev/audit/README.md` runs the policy linter at its end. The steward skill's S8 stops calling an unanswered red a blocked verdict and cites `defect-root-cause.md` and `fix-review.md` step 11, which already made it a `Note:` (card C5).

**The merge of `origin/main`.** One conflict, `dev/governance/roles/fix-review.md` step 11. Main's compacted text (#4798) is kept, with this branch's one clause put into it: the C5 note reads "`Note:` (never a block, C5)". That is this branch's only change to the file. #4838's exemption in `fixer.md` ("Never for a mechanical-only gap", `class-ratchet-red`) and #4798's step 17 are main's text unchanged.

`dev/governance/config/policy_budgets.json` lowers `corpus_tokens` (72206 -> 71488): the prose was deleted, not moved, and the aggregate fell more than `_band` below its cap. 71488 was measured before the merge; the merged tree measures 71495, inside the band, so it is not re-recorded. No cap is raised. `VERSION`, `custom_components/heatpump_optimizer/manifest.json` and `RELEASE_NOTES.md` are untouched. `.agents/skills/steward/SKILL.md` is the output of `node tools/policy/rules_sync.mjs`.

## Head

56697079f439d1c19e871b203620d3fb099d3eff

Everything below was measured at this head on 2026-12-23 against `origin/main` 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0, unless a line says otherwise.

## Mutation proof

Hook mutants, each on a temporary copy run with `--self-test`; both unmodified controls pass on the same route (`stop-selfcheck.sh` 21 passed there, its corpus arm skipping outside a repository; `pre-edit.sh` 31 passed):

- `.claude/hooks/pre-edit.sh`, the generated-rule test reverted to `rel.startswith(".cursor/rules/")`: rc 2, `28 passed, 3 failed` (`FAIL a generated Claude rule is refused`, `FAIL and generated Claude rules on main too`, `FAIL END TO END: a generated Claude rule exits 2`).
- `.claude/hooks/stop-selfcheck.sh`, each of the 11 alternatives of `POLICY_PREFIXES` dropped alone: all 11 rc 2. The two this diff adds: `AGENTS\.md|` gives `FAIL an AGENTS.md turn runs it`; `dev/audit/README\.md|` gives `FAIL a dev/audit/README.md turn runs it`.

## Null control

- `dup_clusters.py --root <empty directory>`: `clusters_checked=31`, and `duplicated_mandates`, `diverging_mandates` and `redundant_copies` all 0.
- The stop hook on a planted dangling citation in `README.md`, not a policy file: rc 0 at main and at the head.
- `gen_probe.sh` on the canonical source `dev/governance/rules/gate-scoping.md`: rc 0 at main and at the head.

## Figures

The finders' harnesses are not in the tree; they are on `refs/heads/r12pre/find/D11-k2` and `refs/heads/r12pre/find/D11-k3`, exported to `$EXPORT`. Each arrow is main -> head.

- `PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding <F> --root .` (sha1 `e3fca6567c90a42e3066a8d5b5a5a08b5138a8a1`), as duplicated/diverging/redundant:
  - `F1` (`#4599`, `D11-k2-13`): 1/0/1 -> 0/0/0
  - `F2` (`#4602`, `D11-k2-14`): 1/1/1 -> 0/0/0
  - `F3` (`#4599`, `D11-k2-15`): 4/0/5 -> 0/0/0
  - `F4` (`#4600`, `D11-k2-16`): 1/0/1 -> 0/0/0
  - `F5` (`#4600`, `D11-k2-17`): 1/0/1 -> 0/0/0
  - `F6` (`#4600`, `D11-k2-18`): 2/0/2 -> 0/0/0
  - `F7` (`#4600`, `D11-k2-19`): 1/0/2 -> 0/0/0
  - `F8` (`#4600`, `D11-k2-20`): 1/0/1 -> 0/0/0
  - `F9` (`#4600`, `D11-k2-21`): 3/0/7 -> 0/0/0
  - `F10` (`#4601`, `D11-k2-22`): 9/0/10 -> 0/0/0
  - `RF1` (`#4603`, `D11-k2-23`): 7/0/8 -> 1/0/1. The one left, `R1-ruling-advisory-fork`, pairs `CLAUDE.md`'s disclosure rule with decision 0011's authorship exemption: two rules from one ruling.
- `python3 $EXPORT/dev/audit/rounds/round12/D11/s2/decision_status.py` (sha1 `4b6afcdbd92e131a268b9ea1e83c672454ea1a69`): `unresolved_in_force` 14 -> 13, `proposed_on_main` 1 (0018) -> 0, `paths_checked_in_force` 165 -> 170, `fm_supersession_gap` 0 -> 0. The 13 left, by decision: 0001, 0006, 0008 and 0009 (two) name the moved briefs directory; 0003 (four) names example paths that never existed; 0009 (one) the moved harnesses README; 0010 the unlanded audit-merge.js; 0013 a bare `vendor/`; 0014 a study pinned at its own commit.
- `gen_probe.sh` (`$EXPORT/harnesses/F/bin/gen_probe.sh`, sha1 `9ab07e127fd2929ec9c5c9eca6da7b6ee6f4ab80`): `.claude/rules/gate-scoping.md` rc 0 -> 2; `.cursor/rules/gate-scoping.mdc`, `.agents/skills/steward/SKILL.md` and `.agents/hooks.json` rc 2 at both.
- The stop hook with a planted dangling citation, in a private clone per end with `origin/main` at its `HEAD` (the method of `stop_probe2.sh`, sha1 `ff7aa7cf09679631ff88c3520d378f6954142a62`, whose own backup path is another machine's): `AGENTS.md` rc 0 -> 2, `dev/audit/README.md` rc 0 -> 2, `CLAUDE.md` rc 2 -> 2.
- `git ls-files | node tools/policy/policy_lint.mjs --corpus-filter`, the files `POLICY_PREFIXES` does not match: `AGENTS.md`, `dev/audit/README.md` -> none. The hook's self-test now asserts it.
- `node tools/policy/policy_lint.mjs --budgets`: always-loaded 3610 -> 3575, corpus 72267 -> 71495, role fixer 6268 -> 6233, role record 7237 -> 7202, role policy 9988 -> 9953; `fix-review.md` 134 lines and 2773 tokens against caps 140 and 2775.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`.
- `node tools/policy/policy_lint.mjs --hooks`: `HOOKS ok`; `session-start.sh` 24, `pre-edit.sh` 31, `pre-bash.sh` 46 and `stop-selfcheck.sh` 35 passed, 0 failed.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`. `node tools/policy/brief_lint.mjs`: exit 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 -I tests/layout.py --guard`: 0 refusals. `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `wc -c dev/programme/RULINGS.md`: 32017 -> 31612. Entries above the Superseded heading, `awk '/^## Superseded/{exit} /^- /{n++} END{print n+0}' dev/programme/RULINGS.md`: 103 -> 99.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 2 script(s) run, 42 scoped out.`
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3256 ENTITY CHECKS PASSED`, exit 0.
- `gh api repos/tvofi/heatpump_optimizer/rulesets/23698884`: `main-protect-checks` holds `pull_request` and `required_status_checks`; ruleset 22628467, `main-protect`, holds `deletion` and `non_fast_forward`.
- `gh api repos/tvofi/heatpump_optimizer/pulls/3575`: merged 2026-11-15T00:24:06Z as `4eea986a62963ad814b30e507a7e1f7da99b53d4`, the merge decision 0018's status line now names.

## Red checks

none

## Forward-carry

- A `policy_lint.mjs` check for decisions that restate a contract (#4601's suggestion) or cite a retired mechanism (#4602's) is not built here: the linter deliberately leaves `dev/governance/decisions/` out of its globs and is a base-pinned grader. Carry: dismissed: out of scope for ADR-R12-017's text deduplication

## Approval

Pending: `@tvofi`'s approving review before the merge (`main-protect-checks`, ruleset 23698884). The diff changes policy: `CLAUDE.md`, `.claude/skills/`, `.claude/hooks/` and `dev/governance/`. No budget cap is raised.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
