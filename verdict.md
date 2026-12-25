Fix review: merge 35456b78f33bf9b38ccff489d4f4340f9d4c042f
pending-ci: gate

Group R12-GOV-inherited-red, finding D13-s2-01, round 1. The fix does what the roster row asks and nothing beyond it: a self-test step the diff reaches, red at the head, is inherited only when the same step is red in main's latest concluded `instrument-self-tests` job. Every other reading of main leaves it INTRODUCED. The body was read from `handoff-wip/gov-inherited-red-body`, and it names this head.

## RESULT lines

| what | measured here |
|---|---|
| finder's `red_blocks.py` (1c24cdd62f), base and head | identical: red_blocks 115, red_inherited 22, red_inherited_step 20. Flat by design, since it reads `head_ready.class_red`, whose code is unchanged |
| the same, `--perturb main-green`, base and head | red_inherited 0, red_inherited_step 0 |
| companion `r12_inherited_selftest_steps.py` (the fixer's, disclosed) | base 34 of 34 blamed; head 21 blamed, 13 cleared by main; null `--main-green` 34 blamed, 0 cleared |
| the body's mutation proof, `review_packet.py:307 LINE_REVERT` | killed; green on the head and on an inert edit |
| my own 10 mutants of `merge_train.py` | 10 of 10 killed, unmutated control clean |
| `--self-test`: `merge_train.py`, `review_packet.py`, `head_ready.py` | 981, 167, 23 checks, 0 failed |
| `harness_headers.py`, `class_ratchet.py`, `structure.py`, `layout.py`, `env_drift.py --claims-only` | exit 0 |
| `rules_sync.mjs --check`, `policy_lint.mjs` | in step, 0 errors |
| one live read of main | the newest push held a concluded job (success): 2 reads |

My mutants: main read with no reached red; main ignored; one shared step clearing all; an unreadable push walked past; pushes read oldest first; cancelled and skipped counted as concluded; success walked past; main clearing the head's timeout; a non-list answer accepted; the branch filter lost. They ran against `_introduced_self_test` and `_inherited_step_self_test`.

## What was checked against the brief

- The four null controls asked for are there and hold: green on main, red on main at another step, no concluded job, an ordinary check red on both sides.
- CI-4 (owner, 2026-11-21) is kept in what it decides: no merge-base job is read and nothing waits on a job of main. The comment above `SELFTESTS` states both halves.
- One rule, two readers: `introduced_at` has two callers, `Train.introduced` and `review_packet.introduced_reading`, and both pass main's job. A search of `tools/` for other callers finds none.
- `VERSION`, the manifest, the notes heading, the claim files and every budget are untouched. The two `closures.json` entries are the new harness in the lists of `class_ratchet.py` and `harness_headers.py`.
- It merges with `origin/main` at 771c3df737; `closures.json` is resolved by its driver. #4887, which was to go first, is in main.
- The refusal the fixer met (`inherited_excess_loc` 810 of 811) is main's own unrecorded row, by the coordinator's note, and is not held against this head.

## Findings

Note: policy: the diff changes a sentence of `dev/governance/rules/defect-root-cause.md` (two generated copies with it), so it is policy text. It changes what blocks a pull request, and it needs tvofi's approving review at the merged head; none is given yet. The batch that carries this head must say so.
Carry: dismissed: the body's Approval section already records it

Note: cost: a reached red reads up to 50 check-run listings of main, uncached, and `introduced` is called from two places in `classify --pr`'s code. The body reports 45 pushes in a row without a concluded job. Today it was one listing. It costs nothing where no reached step is red.
Carry: dismissed: bounded at one page and usually one to four reads

Note: limit: a second failure inside a step main already fails reads inherited. All 13 cleared blocks in the window share the same two steps, one of which runs many self-tests ("the self-tests outside tools/audit/seat/"), so this can hide a new failure there while main is red. The body states the limit, and it is the same as for ordinary checks.
Carry: dismissed: stated in the body and inherent in the finding

Note: wording: when main's job cannot be read, the summary line does not say so; the step is INTRODUCED with no word on why main did not clear it.
Carry: dismissed: fails closed and only the explanation is missing

## Limits

`tests/entities.py` did not finish here: I stopped it after 20 minutes, with 3195 `ok` lines and 59 lines reading FAIL, which I did not sort into its planted controls and real ones. The body reports exit 0 for it, and `gate` settles it. The gate and the mutation table were not run here, by the contract; no CI run of this head was read, so `gate` is pending. The red history of the branch was not read here.
