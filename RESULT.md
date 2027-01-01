Fix review: request_changes 24e4a25e47d20451584926388d61cd1aa600a82b introduced-red
Policy: revise step 19 is enforced on outside reviewers whom the same file tells to run steps 1 to 17 only

Four points block; each is a small repair. Everything else holds.

## Blocking

**B1. `brief_lint.mjs` is red at this head, and CI runs it.** `node tools/policy/brief_lint.mjs`: rc 1 at the head, rc 0 on main 371bff4f1b.
`playbook round: r13: stateless playbook: use round N / N-1 or resolve dynamically ... not a concrete round number`. The line is the new one in `dev/audit/README.md:63`, which names `probe/pre-t-judge-r13-doc-map`. `tests.yml:765` and `prepr.sh` run the same command. The builder's `RESULT.md` records rc 0 for this lint; that is false at this head.
Repair: put the ref name outside the playbook section (for example in a carry that the closure step points to), or move the keyed set into the tree.
Carry: dismissed: repaired in this change itself

**B2. The contract and the tool disagree for outside reviewers.** `fix-review.md`'s last part says an outside contributor's reviewer "runs steps 1 to 17 unchanged". Step 19 is then not theirs, yet `bus.sh adopt` refuses their verdict without the line. The branch's own self-test pins that refusal ("a contributor's verdict without the docs line its change owes is refused").
`docs/CONTRIBUTING.md` ("The review"), which is what a contributor reads, lists all that a verdict needs and does not name the line. So a contributor who follows both texts is refused, and has to publish again. By step 19's own test this is a sentence in user text that the change makes false. `BODY.md` names only verdicts written before the merge, not this.
Repair: "steps 1 to 17 and 19", and one sentence with the line in `docs/CONTRIBUTING.md`.
Carry: dismissed: repaired in this change itself

**B3. A right "nothing noticeable" line is refused when its reason does not open with a letter or digit, or `none` has a capital.** Posted with the real `push-verdict` in a throwaway repository and HOME:

| line | result |
|---|---|
| `Docs: none: internal refactor \| none \| none` | posts |
| ``Docs: none: `LIMIT` is read by no screen \| none \| none`` | refused |
| `Docs: none: "x" is internal \| none \| none`, `none: (internal)` | refused (the parser, called directly) |
| `Docs: None: internal \| none \| none` | refused |

The refusal says "facts without the words searched" and then prints the shape the reviewer already used, so it does not say what to change. A reason that opens with a name in backticks is the usual style here, and a cloud reviewer has ended when the refusal comes.
Cause: `re.match(r"none: *\w", facts)` in `docs_line_fault`. Repair: accept any reason that holds a word character, without regard to case, and add these rows to the self-test. `none: none` is accepted today and should not be.
Carry: dismissed: repaired in this change itself

**B4. The note for a handoff dispatch has no test.** Without `docs_mint "$n"` in `dispatch_handoff`, the whole `bus.sh --self-test` still gives 344 checks, 0 failed. Every review dispatched at a handoff would then be exempt without a word, as "minted before the rule". The body says each dispatch notes its nonce.
Two more second forms survive their full self-test: `dispatch` keeping the reviewed head although the packet's scope is the whole change (bus, 344, 0 failed), and a relayed verdict being exempt (`cloud_relay.sh`, 601, 0 failed; also the docs arms of `bus.sh`), which the script's header and `bus.sh.md` rule out.
Repair: one check for each of the three.
Carry: dismissed: repaired in this change itself

## 1. Policy

- Step 19, `fixer.md` step 6 and the closure step agree with each other. A reader of step 19 alone knows what to list, where to search and what to write. What is owed for a comment, a test or a pure move is not said there, only in the instrument pages and the packet.
- Caps: `policy_budgets.json` is unchanged. `fix-review.md` has 139 lines of 140.
- What was cut: the round count is in `bus.sh dispatch` and `fixer.md`; the self-test lines are in `fixer.md` step 5; the landing of a rebuilt instrument is in `fixer.md` 18; the claim marker is kept. One half-duty is in neither file now: that the body answers a scoped prepr **D12-matrix** line. `fixer.md` step 5 names only self-test lines.

Note: contract: the head of `fix-review.md` still says "Block only on code, tests and harness", while step 19 blocks on a README sentence. I would write "and a false sentence in user text (step 19)" there.
Carry: dismissed: wording for this change's repair

Note: contract: step 19 should say in a few words when nothing is owed ("comments, layout, tests and pure moves owe no line").
Carry: dismissed: wording for this change's repair

Note: contract: restore the D12-matrix half in `fixer.md` step 5, or say in the body that it is dropped. `BODY.md` says both halves are in `fixer.md`.
Carry: dismissed: wording for this change's repair

Note: contract: no text says what the reading costs a reviewer, and the closure step does not say who runs the blind replay.
Carry: dismissed: wording for this change's repair

## 2. Code

Posted through `push-verdict` (throwaway repository and HOME), besides B3:

| case | result |
|---|---|
| merge with a right line | posts |
| merge, line missing / malformed / written as a list item | refused, with the shape |
| blocked `contract`, `harness`, `class-open`, `head-moved`, `conflict`, line missing | refused, with the shape |
| `blocked ... contract: docs-false README.md` with a line | posts |
| comment-only change, no line or a malformed one | posts |
| nonce minted before the rule | posts |
| delta that takes the change back | refused, with the shape |
| head or reviewed head that cannot be read | refused, names what could not be read |
| `request_changes` | refused by the grammar, as before |

`cloud_relay.sh` posts through `push-verdict`, for pull requests and handoffs alike, with the nonce of the dispatch. `app_comment.sh`, `app_approve.sh` and `merge_train.py` read the first line or the commit subject only, so the new line cannot upset them (read, not run). A carry makes no new verdict, so none is asked.

**Owed lines missed.** `meaning_changed`, called directly, says "free" for:

- a whole file renamed: a tool's name, a platform file, a language file. Step 19 lists "names", and the self-test pins the rename as free. One of the last 260 merges renamed whole files (6001b09a55, six tools).
- the same-named constant or function swapped between two files (`D=1`/`D=2` to `D=2`/`D=1`), and two language files swapped
- the order of two definitions of one name in a file; a deleted import that had a side effect
- text in a shell here-document that starts with `#`, or its indentation; spaces inside a JavaScript string
- a docstring that the tool prints as its help

Note: contract: a renamed file should owe the line, since every sentence that names it becomes false. The others are rare; name them in the body beside the residue it already states.
Carry: dismissed: small addition for this change's repair

## 3. `docs-line` on main

Last 200 merges: 140 touch the two folders, 138 owe the line, 2 are free (a833923514, a1bc021e1d, both comment changes). The builder counted 139, 137 and 2.

| merge | a reader could notice | owed | printed start |
|---|---|---|---|
| 579d215312 card | slider and clamp maximum 24 to 26 | yes | empty: **missed** |
| 83c029e3a1 | the mixing valve label, six languages | yes | all of it, 12 rows |
| 0cb9e028e7 | new "Frost hold" section, fields moved | yes | found, among 41 rows |
| d555c0ea75 | new error text | yes | found; 6 of 12 rows are noise |
| 1e387fe8b4 | which zones sit behind the valve | yes | empty |
| 83ec0fc0a5 tool | `PYTHONPATH` of the run | yes | `~PYTHONPATH` |
| 9fdad610b6 tool | wording of a check | yes | 3 rows, none of them useful |
| f0bc7a277d tool | wording of a self-test check | yes | empty |
| 3fc2829816 | nothing (`np.asarray`) | yes | empty |
| 0d0f03a973 | nothing (copy helper) | yes | 1 row of noise |
| 2362d358c0 tool | nothing (generated table) | yes | empty |
| f287883706 tool | nothing (a job name, in `prepr.sh`) | yes | empty |

None was missed. The last four are false ones and cost a `none: <why>` each. The start helps with labels and errors, and says nothing about a number inside markup or a call; it is offered only as a start.

Note: contract: 12 of the 138 owe the line for `tools/ci/selftest_closures.json` alone, a generated table. Exempt it; this is the cheapest saving.
Carry: dismissed: small addition for this change's repair

## 4. Checks

| check | result |
|---|---|
| `review_packet.py --self-test` | 175, 0 failed |
| `cloud_relay.sh --self-test` | 601, 0 failed |
| `cloud_dispatch.py --self-test` | rc 0 |
| `bus.sh --self-test` | 344, 1 failed under heavy load ("a dead holder's lock is taken over", P354); that check passed in three later full runs, on copies with one other line changed |
| `policy_lint`, `check-wave-script`, `rules_sync --check` | rc 0 |
| `brief_lint` | **rc 1** (B1) |
| `field_coverage.mjs`, run to its end | rc 0, 168 runs, 656 s |
| `structure.py`, `comment_ratchet.py`, `closure.py no-copies`, `selftest_scope.py static` | rc 0 |
| `tests/doc_claims.py` | 493, all passed |
| `tests/entities.py` | 3533, all passed |
| scoped gate | `MODE: FULL` (the closure table is a gate file). **Not finished:** 14 scripts ended, all ok, among them `features.py`; I stopped it after about 41 minutes, in `features_plan.py` and `arch_score.py`, since the verdict did not depend on it and CI runs it at the repaired head |

Builder's 13 mutants, run again: all 13 red, the unchanged code green.

Of my 22 second forms, 9 turned checks red. B4 names the three survivors that matter most. The other survivors are in the move test (a count turned into a set; an origin known from any changed file; a name that arrived without having moved; relative imports), the two fetches in `docs_gate`, the placeholder test on the later fields, an unreadable change owing nothing, and the start not being limited to the owed files. One, an empty reason after `none:`, is refused by another test as well.

Note: harness: the check "a name taken from another changed file's different import" leaves the other file unchanged, so it does not test what its name says.
Carry: dismissed: small addition for this change's repair

`selftest_closures.json`: two steps changed, `review-packet` and `verdict-bus`, not three as the builder's `RESULT.md` says. Nothing else in the table moved. An edit to `review_packet.py`, `text_ledger.py` or `comment_ratchet.py` selects both steps.

## 5. Merges

`git merge-tree --write-tree` is clean (rc 0) with `origin/main` and with `handoff-wip/r13-gate-1b`. The joined `fix-review.md` has 140 lines of 140 and reads as one text: the `Seat:` line stands in the opening part, step 19 at the end.

## 6. Body

It names this head and keeps every heading; the body lint gives 0 errors (the red history was not read here). To correct: "Red checks: none" (B1), the outside contributor's case (B2), "each dispatch notes its nonce" needs its test (B4), and the D12-matrix half.
