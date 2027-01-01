Fix review: merge e8222f7e22c60c2e61c053191f6b723c37f13f4a

Delta read: 24e4a25e47 (head of `probe/pre-t-review-r13-docs-change-first`; there is no `-2`) to e8222f7e22, six files. Continued from the stopped seat; it left no logs, so everything below was run again.

## The last review's blocks, each run here

- B1 settled. `brief_lint.mjs`: rc 0. The ref stands under "What to reuse", outside the playbook section, and the closure step points there.
- B2 settled. Outside reviewers run "steps 1 to 17 and 19"; `docs/CONTRIBUTING.md` names the `Docs:` line and when it is owed. It sends the reader to step 19 for the shape.
- B3 settled. A reason opening with a backtick, a quote or a bracket, and `None:`, post; `none: none`, `none: n/a`, `none: ---` and `none: <why>` are refused. Called directly, and through `push-verdict` in the bus self-test.
- B4 settled. The three survivors now have a check each, and each turns red (below).
- Notes settled: when nothing is owed, the cost, the D12-matrix half, who runs the replay, the renamed file, the generated table, the move check's second file.

## Mutants: 8 of the repairs, each in its own work tree, full `bus.sh --self-test`; all red

- handoff note removed: 1 failed. Relayed verdict exempt: 15. Reviewed head kept against a whole-change scope: 3.
- old reason rule: 4. Reason test removed: 6. `<why>` accepted: 3. Placeholder test removed: 2.
- rename rule off: 1. Generated table owed: 1. `name in had` dropped: 1 (packet self-test, the only one run for it).

## Does it refuse the fault, and stay quiet otherwise

- Refused without a line: a changed default, a renamed, new or deleted file, a relayed or blocked verdict, a delta that takes a change back.
- Quiet: comments, layout, a function moved to another or a new file, tests only, the generated table.
- 100 of the last 200 merges (every fourth, two of four shards): 69 touch the two folders, 63 owe the line. The 6 free ones change only `selftest_closures.json`. The three older merges tried: 6001b09a55 (six tools renamed) now owes; a833923514 and a1bc021e1d (comments) stay free.

## Checks at the head

`bus.sh` 356, 0 failed; `review_packet.py` 175, 0; `cloud_relay.sh` 601, 0; `cloud_dispatch.py` 272, 0; `ci_predict.py` 0 failed; `tests/doc_claims.py` 493 and `tests/entities.py` 3533, all passed. rc 0: `rules_sync --check`, `structure.py`, `comment_ratchet.py`, `closure.py no-copies`. `policy_lint.mjs`: rc 1 once, while the history fetch was still running (that log was overwritten, cause not read), then rc 0 in each later run. Body lint: 0 errors, red history not read here. Merge with main 4989674191 is clean. Not run: the scoped gate.

Docs: a renamed file owes the line, the generated table does not, more reasons post | pure move, docs-nonces, docs line, step 19, steps 1 to 17 | none

Note: contract: step 19 says "pure moves owe nothing", while a whole-file rename owes the line. The body says so; the step could add "a renamed file does".
Carry: dismissed: wording only, the refusal names the files
Note: contract: "about 28 k tokens" is the study's upper figure; I did not re-derive it.
Carry: dismissed: the body states its source
