# Round 12 friction-key status (`R12-TRIAGE-FRICTION`)

Measured at `origin/main` `a8912b4682` (2026-12-22) against PR #4081
(`4b3e6a5922`, merged 2026-12-04), the six round-11 round-end friction RCAs
(`6cf55e91f7`, `dev/audit/rca/R11-FRICTION-*.md`), and
`dev/programme/triage/r11-roundend.md` P827 and P835-P843.

Per owner ruling 2026-12-20, routing out of round 12 is not an outcome; every
key below carries its measured baseline, its accepted countermeasure's state at
`a8912b4682`, and its exact remaining action inside round 12.

## Per-key disposition

| Issue | Key | R11 count (A / B, `stats-A.txt` / `stats-B.txt`) | PR #4081 effect / RCA | Countermeasure state at `a8912b4682` | Round-12 action |
|---|---|---|---|---|---|
| #3313 | `class-open` | 56 / 70 in A; 8 / 8 in B (1.44/cycle) | Site rate fell 1.67 to 0.69/d after 2026-12-05; axis blocks rose 3 to 32 (22 `axis d12`). Proposal A and generic probe refused (`R11-FRICTION-CLASS-OPEN.md`). | P841 (`lang_subsets.py` advisory in `prepr.sh`): in flight on `handoff/r12-instr-prepr-simplify` (`c65cadeeae`, not yet merged). P842 (widened D12 cell ledger, caller line, writer-reader clause): deferred on in-round proof/shadow conditions (`r11-roundend.md` P842). | Lands via `R12-INSTR-PREPR-SIMPLIFY` (P841); P842 conditions stay within round 12 triage; no round-13 deferral. |
| #3314 | `mutation-vacuous` | 58 / 79 in A; 3 / 3 in B (1.52/cycle) | #4081 re-landed `prepr` 7d rules A/B (`0e5d03b837`); per-verdict rate flat (12.6 to 12.2 per 100 `merge` verdicts), per-PR share 12.7% to 10.5% (`R11-FRICTION-MUTATION.md`). Tools lane and extra operators refused. | Rules A/B and `LINE_REVERT` (`b6b90431ea`) merged. P839 (rule C advisory in `prepr.sh` 7d `unpinned_line`): in flight on `handoff/r12-instr-prepr-simplify` (`c65cadeeae`, not yet merged). | Lands via `R12-INSTR-PREPR-SIMPLIFY` (P839); verify post-merge count at round-12 `--stats`. |
| #3369 | `other (untaught)` | 37 / 46 in A; 3 / 5 in B | 58 red spellings and 17 conflict spellings routed outside `VERDICT_CLASSES` / `MECHANICAL_CLASSES`, causing 27 re-cut/override dispatches (`R11-FRICTION-UNTAUGHT.md`). | P838 **merged** via PR #4822 (`a90b58985a`) and PR #4824 (`a8912b4682`): `introduced-red` added to `VERDICT_CLASSES` and `MECHANICAL_CLASSES`; `VERDICT_ALIASES` folds 10 red spellings to `ci-red` and 3 conflict spellings to `conflict`; read by `parseVerdict`, `policy_lint.mjs --verdict-aliases`, `bus.sh`, `review_strength.py`, `review_packet.py`, `check-wave-script.mjs`. | Ready for close once round-12 `--stats` confirms only genuinely new words enter `other (untaught)`. |
| #3637 | `introduced-red` | 17 / 21 in A; 0 / 0 in B | `review_packet.py` emitted an untaught word (`R11-FRICTION-UNTAUGHT.md`, `R11-FRICTION-RED-AT-REVIEW.md`); `ci-red`/`introduced-red`/`tests-red` fell after 2026-12-03 (`78bd021648`, #4081 inherited-red wiring). | P838 (`introduced-red` taught and mechanical) **merged** (#4822); P836 (`unit_reds` over `gating_names(required)` in `head_ready.py` / `merge_train.py`) **merged** (#4824). P835 early-return watcher not yet in tree (see note below). | Ready for close on vocabulary + dispatch-unit repair; P835 tracked under #3656. |
| #3656 | `ci-red` | 41 / 56 in A; 0 / 0 in B | 65/114 red-at-review blocks in flight at dispatch, 18/114 known-red non-mutation (`R11-FRICTION-RED-AT-REVIEW.md`); after 2026-12-03, `ci-red` 9.3 to 7.5 per 100 `merge` verdicts. | P836 **merged** (#4824). P835 (20-dispatch shadow early `ci-red` return watcher) is **absent** from `tools/audit/seat/` at `a8912b4682`, though `dev/programme/RULINGS.md` records it as implemented in PR 2 alongside P837. | Wire the P835 20-dispatch shadow watcher in the reviewer harness (orchestrator/seat harness) inside round 12 before closing #3656; reconcile the `RULINGS.md` PR 2 note. |
| #3706 | `dev/governance/roles/fixer.md` (legacy friction key) | 37 / 65 in A; 9 / 22 in B (bucket: 71 PRs / 121 entries matching `fixer`) | Top recurring theme: 15 PRs / 19 entries on stopped/skipped local `--pin-killed` runs (~17 min/cycle) caused by `dev/governance/rules/ci-autofix.md:79` contradicting `fixer.md` step 2 (`R11-FRICTION-FIXER-MD.md`). Key split and probe fallback refused; `hpo-fixer` template alignment out of tree (P848). | P840 precondition P843 is **enforced** at `a8912b4682`: GitHub `tests / mutation` (`tools/ci/prelude.py` `UNITS["tests"]`, gated by `tools/ci/gate.py`) and ciproxy (`tools/audit/seat/merge_train.py` `require_mutation` for `custom_components/`, `tools/audit/seat/head_ready.py` `parse_ci_receipt`). **Built in this PR:** deletes the contradicting handoff `--pin-killed` clause from `dev/governance/rules/ci-autofix.md` and syncs `.claude/rules/ci-autofix.md` and `.cursor/rules/ci-autofix.mdc`. | Closes #3706's recurring in-tree cause once `@tvofi` approves this policy PR (`.github/CODEOWNERS` covers `/dev/governance/rules/`). |
| #3922 | `tests-red` | 13 / 14 in A; 0 / 0 in B | After 2026-12-03, `tests-red` 2.5 to 1.7 per 100 `merge` verdicts; untaught spelling routed to `other` (`R11-FRICTION-UNTAUGHT.md`, `R11-FRICTION-RED-AT-REVIEW.md`). | P838 (`tests-red` -> `ci-red` alias) **merged** (#4822) and P836 (`unit_reds`) **merged** (#4824). | Ready for close once round-12 `--stats` confirms `tests-red` folds to `ci-red`; P835 tracked under #3656. |
| #3961 | `head-moved (rework)` | 87 / 147 in A; 0 / 0 in B (2.72/cycle) | 142/147 deltas merge `main`; 29/107 main-only moves blocked (16 reds); file-disjointness carry refused (`R11-FRICTION-HEAD-MOVED.md`). | P837 (`carry-shadow.jsonl` appended at `tools/audit/seat/bus.sh` dispatch with no routing change) **merged** (#4824). | Evaluate 1-week `carry-shadow.jsonl` rows at round-12 round-end triage per `RULINGS.md` and close #3961 with the figure. |

## Measurement blocker fixed in this PR

`R11-FRICTION-RED-AT-REVIEW.md` section 0 documented that
`node tools/policy/policy_lint.mjs --stats --since v10.0.0` aborted on stamp
commit `62a4f29c3d` (`v10.4.10: stamp buffer-room ambient fallback (#4154), DHW
guess seed (#4293), cold-rank cleanup (#4289), CI flake hardening (#4291)`),
because `fetchPullsBySha` sent the stamp's trailing `(#4291)` through
`resolvePrFromCommit` and `confirmGapMerge` when `/commits/<sha>/pulls`
answered `[]`. This PR skips `STAMP_SUBJECT_RE` (`/^v\d+\.\d+\.\d+: stamp\b/`,
matching `tools/release/stamp.py`) when the API returns no rows, while keeping
API rows authoritative and non-stamp squash subjects fail-closed.
