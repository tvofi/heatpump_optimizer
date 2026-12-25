Fix review: merge 21796090fdc89e2c534d6db96ad30c6e36fddef5
pending-ci: gate

The join of the tools batch, main 638ef80f to this head. Each member has its own review; judged here is only the join: what was resolved by hand, the batch's own commits, and the policy text it carries. By reading, with the light runs named below. The boxes at this head are owed.

## Members

Each is an ancestor of this head, and line 1 of its verdict is `Fix review: merge` at exactly this sha.

| Member | Verdict |
|---|---|
| test barriers 7ed69ac4560c43b224eb30004fe4e8be448f05da | probe/pre-test-barriers-r4-7ed69ac4-local |
| test gates 41b7402ce68999070b5f4083db55e62280c4e9c6 | probe/pre-test-gates-f-41b7402c |
| regret oracle 0eccfb377e2cdc5733d5462735bac680ea743da0 | probe/pre-eval-regret-installs-f-0eccfb37-local |
| #4896 5c977e21b367d329938e1f0bdc8108fb65a5c280 | verdict/4896, signed |
| policy self-tests e60a7d78d35299bff178e0c47d185e79e9274137 | probe/pre-gov-selftest-policy-e60a7d78-local |
| ledger tools 326e712f4ce452a5308a99227724ec0fd764050e | probe/pre-gov-ledger-tools-326e712f-local |
| inherited red 35456b78f33bf9b38ccff489d4f4340f9d4c042f | probe/pre-gov-inherited-red-35456b78-local |
| merge classes 98cee42b4de2b675a8c938daabc259512ce17c38 | probe/pre-gov-merge-classes-98cee42b-local |
| coverage read a6e7e8371fcc3b5970d6455da8b58fd449b2c28d | probe/pre-eval-coverage-read-a6e7e837-local |
| metrics 13639a74debc342fb97a09054d04bde88fad80f6 | probe/pre-gov-metrics-13639a74-local |
| tool texts c49d43d02195ae016f9a3d0675a4a64aa84bce57 | probe/pre-text-tools-stable-c49d43d0-local |

It also takes main v11.1.0 and v11.1.1 at 95d258172f. The verdict holds if #4922 reaches main with exactly that tree.

## Resolved by hand

Every merge was made again with git and compared. Four of them hold a hand edit; all read right.

- a4b434b3: the learner registry's two rows take the longer guard list of each side; `features_cycle.py` keeps both sides' sections; the freeze count is one number.
- aaa4ca6c: `scopes.json` keeps the split seats; `_P2_CYCLE` keeps `_actuate_plan`; the two spellings of the fence reader become one that takes a method, a function and a lambda's own call.
- 227e86dd: `_P2_FENCED` leaves out the two what-if steps v11.1.1 runs from the gate. Compared here with every fence in the package: none missing, none too many. `cycle_lane.py` keeps the batch's counters and v11.1.1's replay by job.
- 21796090: the refusal text of `review_packet.py.md` matches the code: a step red on main too is not the pull request's, an unread job is an advisory until the third unread render, a running one is an advisory.

## The batch's own commits

- ad3b008c, 99585f95: `entities.py` follows batch C's guards, its overlap rule and two lookups, each with its reason.
- 4da481a8: the refusal texts another script asserts are named with it, which answers the one red of `features.py` at 99585f95. The self-test table is recorded on Linux.
- fd379696: the CI predictor selects N-finally-return for JavaScript, which its enumerator now reads, and the mutant router reads the generator's fault line. These were the two real reds of the self-test box at 99585f95.
- a351719f: the freeze count, which the file at this head matches.

No budget rises. The one line in `custom_components` is a comment that names the script a check moved to.

## Open at this head

- The closures box at 99585f95 failed: `closure.py check` listed 11092 inert files that `entities.py` opened and its record does not hold (112 at this head). I did not find what opens them. The box at this head must be green, or the record or the read repaired, before the merge.
Carry: R12-CLASS-CLOSE-GOV
- Run by me: `mutant_router.py --self-test`, 50 checks, 0 failed; `rules_sync.mjs --check`, in step. `ci_predict.py --self-test` did not finish here. No suite was run by me.
Carry: dismissed: the boxes at this head answer it

## Owner approval

The batch changes policy text, which needs the owner's approving review and must be named in the body: rule 2 of `CLAUDE.md`, decision 0013 with its amendment of 24 December, and `defect-root-cause.md` with its two generated copies. The first two are byte-equal to the reviewed 98cee42b. The body was not on origin when this was written, so it was not read.
Carry: dismissed: a condition of the merge, not of the code
