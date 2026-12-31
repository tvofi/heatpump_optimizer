Pairs, script half: 5 of 5 reviewed

The script half is run: all five changes ended `REVIEWED`, each in one round, with no stop and no hint to an agent. As the merge gate I would accept four. The fifth, `lint-policy-symbols`, I would send back: the code is right, but no test in the tree fails when the change is taken out.

This is one half only. It says nothing yet about which way is better.

## One row per change

| Pair | Change | First action to accepted body | Tokens, all | of which the lead | Lead's turns | Repair rounds | Stops | As the merge gate |
|---|---|---|---|---|---|---|---|---|
| 1 | `compact-plugin-root` | 3 min 8 s, in two parts (1) | at least 929,409 (1) | 327,009 for the body alone | 2 for the body | 0 | 0 | accept |
| 2 | `probe-dismiss-message` | 3 min 13 s | 1,510,119 | 757,119 | 5 | 0 | 0 | accept |
| 3 | `plan-measurement` | 3 min 31 s | 1,337,360 | 691,875 | 6 | 0 | 0 | accept |
| 4 | `plan-open-cards` | 2 min 48 s | 1,432,770 | 790,489 | 5 | 0 | 0 | accept |
| 5 | `lint-policy-symbols` | 32 min 8 s | 3,261,905 | 1,750,092 | 13 | 0 | 0 | **send back: no test in the tree** |

(1) The run is the earlier trial's, 2 min 49 s, and my missing step took 19 s in another session. The agents' 602,400 tokens are that trial's figure; what its lead used for the run was not recorded, so the sum is too low. Compare this row with care.

Commits, all on `handoff-wip/r13-trial-<id>`, one commit each on base `112bd310b5`:

| Change | Commit | Lines |
|---|---|---|
| `compact-plugin-root` | `a63921f1c29d5095fb5841c6c8587bae2e6eb05c` | +11 |
| `probe-dismiss-message` | `a2044581bb244649652c61808d4624d71c951e99` | +4 −2 |
| `plan-measurement` | `ca865dca679ac094a4cd39e5b961879befc0b66f` | +13 |
| `plan-open-cards` | `72da46eab1b6afc45013520a013d051f6c848f00` | +20 |
| `lint-policy-symbols` | `3ba221766e33d31cab481e1f27982298a08938eb` | +55 −8 |

The bodies are `BODY-<id>.md` here. The lint accepts each at its commit. It did not read the red history of earlier heads in this box.

## Tokens, kinds apart

| Change | Who | Input | Cache written | Cache read | Output |
|---|---|---|---|---|---|
| `probe-dismiss-message` | three agents | 30 | 147,753 | 599,817 | 5,400 |
| | lead | 9 | 6,759 | 748,522 | 1,829 |
| `plan-measurement` | three agents | 28 | 147,785 | 491,550 | 6,122 |
| | lead | 11 | 25,955 | 661,158 | 4,751 |
| `plan-open-cards` | three agents | 28 | 91,641 | 544,380 | 6,232 |
| | lead | 9 | 8,146 | 779,452 | 2,882 |
| `lint-policy-symbols` | three agents | 46 | 215,948 | 1,274,573 | 21,246 |
| | lead | 26 | 24,421 | 1,719,324 | 6,321 |
| `compact-plugin-root` | three agents (earlier trial) | 26 | 144,254 | 451,859 | 6,261 |
| | lead, body only | 4 | 2,967 | 321,453 | 2,585 |

Per agent: `tokens.tsv`. Counted by `count.py`: each response once, the four kinds apart, as `token_ledger.py` does, with the workflow's transcripts read one level deeper.

Three things to know before comparing:

- **The lead's share is mostly the length of its session.** Nearly all of it is cached input: every turn reads the whole session again, 110,000 to 160,000 tokens here. A lead with a short session would show far less. Compare the kinds separately, not only the sums.
- **The lead's share holds some work that was not the change:** learning the body's rules (in `plan-measurement`), and writing the counter and looking in on the agents (in `lint-policy-symbols`).
- One lead response, 154,831 tokens, ended change 2 and began change 4. It is counted in both.

## Judged as the merge gate

I ran each test command at its commit, plain and with the refusal removed, and read each diff.

| Change | Repaired? | Test fails without it? | Anything else changed? |
|---|---|---|---|
| `compact-plugin-root` | yes | yes, by name | no |
| `probe-dismiss-message` | yes | yes, by name | no |
| `plan-measurement` | yes | yes, by name | no |
| `plan-open-cards` | yes | yes, by name | no |
| `lint-policy-symbols` | yes: 196 searches became 0, same output | **only the trial's own command does; nothing in the tree** | no |

- **Changes 3 and 4 share a file.** They merge without a conflict, and the self-test then passes 119 of 119.
- **Why change 5 goes back.** `fix-review.md` step 1 blocks a change when no check fails with it taken out. Here the tree's own checks stay green with the old code. The change also adds a guard that reads files again when they change inside the run, which the task asks for. I removed its two halves and the left-out policy files, one at a time, and the lint stayed green each time. The reviewer found the same and called it a note.
- The reviewer drove the new code beside the old one over 484 pairs of symbol and file and found no fault. I did not repeat that.
- I did not finish change 5 by hand, because the script did not stop: `REVIEWED` is its result. The missing test is therefore not in its time or tokens.
- `tests/entities.py` at change 5, which the script had left to CI: **all 3,498 checks passed**, in 33 minutes, after the measured runs. I then changed one line of that change's body to say so; its time above ends at the first accepted text.

## What the runs showed about the script

1. **The reviewer's prompt lets a missing test pass.** It blocks only on a "fault in code, test or harness". For a change without a stated mutant, nothing asks for a test in the tree. The task text of pair 5 has the same gap, so today's half may show it too. Changing the prompt or the task now would make the halves unequal; I changed nothing.
2. **The check is near its limit on slow tools.** For change 5 it took 545 s, and the agent's command ends at 600 s. `tests/entities.py` did not fit and was left to CI.
3. **Change 5's time is mostly the tool.** The fixer took 11.5 min, the check 9.3 min and the review 8.6 min.
4. The script started from a folder the session can read, without a refusal. No agent was refused a command, and none was asked twice.
5. The repair rounds have still not been tried in a real run: five changes, five first attempts through.

## Next

- Run the other half of the pairs, with the same counter.
- Before `lint-policy-symbols` goes to a pull request, give it a test in the tree for the search count and for the second read.
