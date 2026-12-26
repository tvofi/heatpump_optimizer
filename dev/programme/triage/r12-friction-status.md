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

## Reading of 2026-12-25 (`R12-GOV-metrics` part p3)

Measured at `771c3df737`.

| Issue or key | Reading | Disposition |
|---|---|---|
| #3656 `ci-red` | `r12_early_red_replay.py` over the 20 newest readable reviewer dispatches (2026-12-23): 14 returns, **11 of them wrong**, 133.0 min saved by the other 3. | **Stays open** with the list below. The shadow is not passed. |
| #3961 `head-moved (rework)` | `carry_replay.sh` over 2026-12-18 to 2026-12-25 05:00Z: 54 pairs of successive verdict heads, 0 CARRY, 54 FRESH-REVIEW, 0 undecidable. | **Stays open.** The live shadow runs from 2026-12-25 00:06Z, one week. |
| #4792 `gate-scoping.md` | 6 pull requests, 11 entries: 5 disclose a run as ruled, 3 are one mechanism, 3 are single causes. | `dev/audit/rca/R12-FRICTION-gate-scoping.md`; one countermeasure proposed. Ready for close on that record. |
| #4793 `defect-root-cause.md` | 3 pull requests, 3 entries: 2 are a brief at odds with the rule, 1 is a tool's read. | `dev/audit/rca/R12-FRICTION-defect-root-cause.md`; refusal recorded. Ready for close on that record. |
| `absorb-verify` | 7 blocks on 6 pull requests since 2026-12-03; none found a fault in the table. | `dev/audit/rca/R12-FRICTION-absorb-verify.md`; the second review is proposed for deletion. |
| `carry-audit` | 5 entries, 2 causes, the first repaired by `5e7288a6c1`. | `dev/audit/rca/R12-FRICTION-carry-audit.md`; cannot recur as a key. |
| `features-freeze` | 3 entries, 3 causes. | `dev/audit/rca/R12-FRICTION-features-freeze.md`; refusal recorded, cannot recur as a key. |
| `fixer-step-2` | 4 pull requests, 4 entries in round 11 (#3726, #3928, #3978, #4041): 3 state the cost of driving `tests/features.py` per mutant, 1 the ledger's anchor rule. | **Record refused.** The step is a part of `fixer.md`, whose record is `dev/audit/rca/R11-FRICTION-FIXER-MD.md`; part p1 folds the key into it. |

### #3656: the replay

    python3 -I dev/audit/harnesses/r12_early_red_replay.py --from dev/audit/rca/r12-early-red/dispatches.json

prints `dev/audit/rca/r12-early-red/reading.txt`: every dispatch, every disagreement with the checks that were red,
and the 7 dispatches left out because no verdict at the head carries their nonce. They are in no total.
43 dispatches were on origin; the 20 cover 08:38Z to 12:07Z of one day.

- **Eight wrong returns are heads the reviewer merged** (#4780, #4834, #4839, #4840, #4865, #4866, #4868 and the
  second dispatch of #4869). At three more (#4863 twice, #4869) the reviewer blocked, and the red cleared at the
  same head without a push.
- **In 10 of the 11 the red is a cancelled run**, which `run_state` reads as red. The other is a failed
  `pr-contract` on #4780 that a later run cleared before the dispatch.
- **In 9 of the 11 the red came before the dispatch**, and in 2 of those it had already cleared by then:
  `first_owed_red` answers the first red of the head's history, not its state now.
- The 3 returns that are not wrong are heads with `tests / mutation` red at the dispatch. Their reviewers
  blocked for another reason (`class-open`, `stress-unmeasured`, `merge-conflict`), which an early return would
  not have found.
- No verdict in the window says `ci-red` without an owed red.

### #3961: the replay

    python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --only N-gate-yield --since 2026-12-18T05:00:00Z --until 2026-12-25T05:00:00Z --out FILE
    bash dev/audit/rca/r11-friction-families/carry_replay.sh . FILE

read 192 verdicts on 132 pull requests; the output is `dev/audit/rca/r11-friction-families/carry-replay-r12.txt`.
18 of the 54 pairs follow a `merge` verdict; 16 of those 18 were answered `merge` again. Zero CARRY is what the
dispatcher leaves behind, not a rate: `bus.sh dispatch` already refuses a reviewer for a CARRY after a `merge`
verdict, so such a move has no second verdict and is no pair here. Control: over the documented pair of #2876
(`253dc4867c` to `e0237e6d0e`) the same script answers CARRY, and over #2933's hand-resolved merge FRESH-REVIEW.

### The landing benchmark (`R11-PRE-PARALLEL-PIPELINE` carry 0)

Inputs: `train.log`, `green-at.json` (538 instants) and `no-green.txt` (78 heads) of
`handoff-wip/r12-gov-metrics-inputs` at `42ac5ccaf3`.

    python3 tools/audit/merge_throughput.py flow --repo CLONE --remote bench --tree 771c3df737 \
      --bench-green green-at.json --train-log train.log --bench-since 2026-11-16T00:00:00Z --until 2026-12-16T23:59:59Z

| landing path | merges | median wait from the later of verdict and green | wrong merges |
|---|---|---|---|
| train | 200 | 112.9 min | 0 |
| chain | 238 | 59.7 min | 2 (#4159, #4222: the newest verdict was a block) |

39 merges had a verdict and no green instant and are left out. The rule was fixed before the data: a wrong merge
retires the chains, so it answers `retire the chains`; the null arm and the planted 30% gain answer the same, over 144.
**The reading ends on 2026-12-16**: no train ran after it, so every later merge would count as `chain`.

**One input is a substitute.** Origin keeps no `review/` ref for most merges of this window, and on the refs alone the
bench reads n=0. CLONE holds instead one ref, `refs/remotes/bench/review/posted`, with a commit per `Fix review:`
comment, dated when it was posted (1328 comments since 2026-11-14;
`python3 dev/audit/rca/r12-friction-keys/posted_verdicts.py CLONE 2026-11-14T00:00:00Z` writes it). Over the 201 verdicts that have both, the comment
is a median 0.8 min later than the ref.

### The six keys read with `--stats`

`node tools/policy/policy_lint.mjs --stats --since v11.0.0` at `origin/main` `771c3df737`: 107 merged pull requests in
four days, 112 `merge` verdicts. The round-11 rate is the later half (from 2026-12-03) of the round-11 records.

| Issue | Key | Pull requests / entries | Per 100 `merge` verdicts | Round 11 | Disposition |
|---|---|---|---|---|---|
| #3313 | `class-open` | 3 / 3 | 2.7 | 16.3 | stays open: at the threshold; `dev/audit/rca/R12-FRICTION-CLASS-OPEN.md` |
| #3314 | `mutation-vacuous` | 2 / 2 | 1.8 | 12.2 | close: below the threshold |
| #3369 | `other (untaught)` | 6 / 6 | 5.4 | no rate recorded | stays open: over the threshold; `dev/audit/rca/R12-FRICTION-UNTAUGHT.md` |
| #3637 | `introduced-red` | 0 / 0 | 0 | 2.4 | close: the word is taught and unused |
| #3706 | `fixer.md` | 0 / 0 | 0 | no rate recorded | close, on weak evidence: the 107 bodies hold two friction entries in all, so a zero says little; a recurrence reopens it |
| #3922 | `tests-red` | 0 / 0 | 0 | 1.7 | close: folded into `ci-red` (5 / 6) |
