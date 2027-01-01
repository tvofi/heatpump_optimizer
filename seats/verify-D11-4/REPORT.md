# verify-D11-4: votes on 7 findings of D11-s3

Box: 4 vCPU, 15 GB, shared; every number here is a count and does not move with load. load1 4 to 27 during the runs, thread_factor 1.0.
Sandboxed runs need a clone with its own objects: a `git clone --shared` clone borrows from a path sandbox.sh hides, and its git calls fail. My first runs were on such clones, were discarded and taken again.

## D11-s3-01: verify, medium

- value: 0 of 5 live rosters linted by the job command
- metric_definition: live rosters whose own planted unknown `after` name is printed by any of three CI commands (brief_lint without arguments, check-wave-script, policy_lint)
- method: v01_rosters.py: one unique unknown `after` name planted in each of the five rosters at once, the three commands run on that tree, the names looked for in their output
- attacks: Another gate reads them? check-wave-script and policy_lint run on the planted tree: 0 of 5 named, rc 0. Rule dead? Named on the command line the five are refused: 5 of 5, rc 1. Perturbation (default list also reads ROSTERS_DIR): see reproduced. Leave-one-out: each roster alone is 0. What stops it today: roster_edit.py --push lints the one file it writes, so the gap is a roster that reaches main another way, and a later break of a citation in a roster nobody re-pushes: 26 errors stand in the five now. The house does nothing wrong; a developer is sent to a group or line that does not exist. Medium: a job step named for the rosters reads none of them and is green.
- reproduced: linted 0 of 5, planted default rc 0, planted named rc 1, 26 standing errors over 1180 groups; with --perturb: linted 5, clean default rc 1, planted default rc 1
- independent_value: 0 of 5 (null, files named: 5 of 5)
- reachable: yes: the tests / briefs job runs exactly this command on pushes and pull requests; no Home Assistant path is involved
- class: N-move-stale-path
- seam_rule_enumerates: partly: the rule meets brief_lint main(), but check-wave-script.mjs:156 lists .claude/workflows for the same roster names through listDir() and the pattern meets only the definition of listDir; that seam has the same fault (0 of 5 named)

## D11-s3-02: weaken, low

- value: 3 of 5 refusals without a self-test arm; 2 of them would admit when emptied
- metric_definition: `raise Stop` statements of Train.policy_gate that merge_train.py --self-test never executes (line events on that function)
- method: v02_policy_gate.py: the self-test run under sys.monitoring; a statement no arm executes cannot be pinned by any arm
- attacks: Right statements? The three never executed (3698, 3713, 3718) are the three whose emptying leaves the self-test at rc 0; the two executed (3702, 3708) turn it red. Same consequence for all three? No: emptying 3698 admits nothing in the driven cases. Is the path met in practice? An approval posted by the train itself under an expired mandate is judged inside approval() and refused at 3702, which has an arm; 3713 needs the owner's own approval at that very head, linking an expired mandate. What stops it today: the gate itself refuses both cases, as the unedited drive shows. So nothing wrong is merged now, and after a future loss of the line what lands is a head the owner approved in person. Weakened from medium to low for that. Overlaps D11-s3-04 in kind: this is one program of that class, though none of its three lines is in the 826 list.
- reproduced: refusals 5, unpinned 3, admits_emptied 2; unedited copy rc 0 and refuses both cases; lines 3702 and 3708 emptied give rc 1
- independent_value: 3 of 5 never executed (3698, 3713, 3718)
- reachable: in the merge train only, for a policy pull request with an owner approval that links a mandate by its comment address; no Home Assistant path
- class: I1
- seam_rule_enumerates: yes for this program: perturb.py --only on merge_train.py walks each of its refusal statements; it does not reach the same mandate reading in tools/policy/budget_raise_gate.py

## D11-s3-03: verify, medium

- value: 41 of 146 steps green over silent programs; 40 of 146 when only the self-test entry is skipped
- metric_definition: gated self-test steps that exit 0 when each program they start keeps its production behaviour and only its self-test entry returns at once
- method: v03_selftest_skip.py: one early exit put behind the self-test argument of every program a step starts, each step run in the sandbox; second arm prints "0 checks, 0 failed" before it returns
- attacks: Is an emptied file a fair edit? It would break the tool in use and be met elsewhere, so mine leaves the tool working: still 40. The one step of difference, owner-only-channel, takes no self-test argument, so my edit does not reach it: it runs in full, about 100 s. The harness prints 41 when that run ends inside its limit and 40 when it does not; only 40 are blind to the edit. Vacuous tally: with "0 checks, 0 failed" printed the count stays 40 and no step that greps turns green. Null: the steps that grep a tally are red, 0 of them blind. Does another control meet it? selftest_wiring.py --check is rc 0 over the tree with all of them skipped: it asks that a self-test is wired, not that it ran. tests/entities.py demands a tally of a few programs itself (orchestrator_tick, the priority scripts), none of them a program of a blind step; see not run. What stops it today: nothing fails now, every one of these self-tests does run; the gap bites on a later edit that returns early. The list holds the scripts that push and approve, so medium stands. NOT RUN: a complete tests/entities.py over the skipped tree. The one combined run stopped before its end because my first edit hid a docstring enumerate.py reads; the edit is repaired, the run was not repeated for time. Kin of D11-s3-04.
- reproduced: blind 41 of 146, blind_with_grep 0
- independent_value: 40 of 146 (silent), 40 of 146 (prints 0 checks)
- reachable: yes: the instrument-self-tests job runs these steps on pull requests and main; no Home Assistant path
- class: I3 (nearest; N-silent-zero describes the vacuous pass itself)
- seam_rule_enumerates: yes for the steps of this one job: tally.py walks all 146; self-tests started by other jobs or by entities.py are outside it

## D11-s3-04: verify, medium

- value: 40 of 40 sampled refusals go unnoticed by their own self-test; at least 1 of the 40 is held by tests/entities.py
- metric_definition: of 40 listed refusals drawn with seed 13 from the 645 whose self-test takes under 100 s, those whose removal leaves the program's own self-test at its unedited exit status; beside it, whether the statement was executed
- method: v04_sample.py: the statement replaced by one that records it was reached; own self-test run in the sandbox; 12 refusals recorded as controlled as the positive arm
- attacks: Positive arm: 11 of 12 turn the self-test red; the twelfth (agy_compact_done.sh:172, Python inside a shell file) is an artefact of my wrapper and is red under the finder's edit. First pass gave 34 of 40; the other 6 were shell `die` words my wrapper made a syntax error, and survive with the wrapper repaired (two of them by the finder's harness too). Is the title too wide? Yes: the count asks the self-test steps only. With the 40 emptied together tests/entities.py turned red on the recarry agreement check, which is review_carry.py:348, one of the 40; so "every control green" is false for about 1 in 40 and 826 is an upper bound. That run also turned red on two self-tests (orchestrator_tick, case_select) that pass alone over the same edits, cause not found, and it stopped before its end on an artefact of my other edit, so its later sections were NOT RUN. Consequence: most are reads that fail (no temp directory, an unread page), where a lost refusal costs a worse message. But 159 of the 826 sit in the merge, approve, push and release tools, app_approve.sh:827 (the posted review reads back as APPROVED) among them: medium for those, low for the rest. 645 of 826 were in the sampled frame; slower programs were not sampled.
- reproduced: unpinned 826 of 2960 in 141 programs, 655 never executed, 426 open (from the recorded rows); cells retaken with perturb.py: body_patch.sh:188:7, body_patch.sh:163:71 and app_approve.sh:827:4 green, agy_compact_done.sh:172:0 red
- independent_value: 40 of 40 survive, 36 of 40 never executed (the finder's share is 655 of 826)
- reachable: yes as tool code run by seats and CI; no Home Assistant path
- class: I1
- seam_rule_enumerates: yes for the statement shapes inventory.py knows (raise, die, nonzero exit or return, appended error); it leaves out programs with no self-test and the pins held by gate scripts such as entities.py

## D11-s3-05: verify, medium

- value: 9 of 9 named jobs unnoticed when emptied
- metric_definition: failing checks that tests/entities.py and nine other readers of the seven workflow files add when all nine jobs are emptied at once; none added clears each of the nine
- method: v05_entities.py (complete runs of entities.py over the unedited and the emptied tree) and v05b_other_readers.py (six self-test steps whose trace opened a workflow, harness_headers, policy_lint, check-wave-script)
- attacks: Group edit hides a member? Only if two edits cancelled; no new line appeared at all, and the finder has each job alone. Positive control: governance.yml:policy-docs emptied alone turns entities.py red, as recorded. Other readers: 0 of 9 change exit status. Equal weight? No: wave-script and hassfest are among the units the CI gate requires, and an emptied one is judged as passed; the Dependabot approval, the graph submission and the nightly record are services whose loss shows as work not done. What stops it today: .github/workflows is under the owner's review in CODEOWNERS, so emptying needs an approved diff; nothing is emptied now. A lost hassfest step would let a manifest Home Assistant refuses reach a release, so medium stands for the two gate jobs and low for the other seven. The 9 are of 54 decided jobs, not of all jobs in the tree.
- reproduced: 9 jobs emptied together with the finder's edit: entities.py 2 of 3527 checks fail, the same two as unedited; policy-docs alone: detected
- independent_value: 0 new failing lines in entities.py, 0 of 9 other readers notice
- reachable: yes: GitHub Actions jobs; hassfest guards what Home Assistant loads, the others do not touch the integration
- class: I3
- seam_rule_enumerates: partly: jobs.py and jobs_entities.py walk every job, but the finder's rows decide 54 of them and the rest are open

## D11-s3-06: verify, low

- value: 2 of 2 red-baseline kinds end the whole lane at exit 0 once the added sites have a disposition; 0 of 2 while they have none
- metric_definition: exit status of mutation_table.main with the arguments of the pull-request job, over a commit that adds three mutable production sites, when every driver run times out or fails a check
- method: v06_lane_end_to_end.py: a real planted commit in a clone, the whole main() driven, only run_script replaced; arms with the sites unpinned and with them taken as pinned
- attacks: Is the function the lane? Whole-lane drive: with unpinned added sites main() refuses at exit 1 BEFORE any baseline runs (the unpinned-site ratchet), so a new site cannot slip through on a red baseline; the finding holds only for the re-drive of sites already recorded. Null: green drivers with surviving mutants exit 1. Claim corrected: "nothing but fix-review.md's instruction tells it" is too wide, since batch_build.py refuses a Track B head whose lane prints INCONCLUSIVE although it exited 0. On the pull request itself nothing shows the word: the job writes no summary, and mutation-pins runs only when the lane fails. The lane is among the units the CI gate reads as required on a pull request, so its green counts. Consequence: a lost re-check, no wrong merge of an unrecorded site; low is right.
- reproduced: 4 of 4 shapes exit 0 at scope changed; 0 of 4 at --scope full; green baseline returns None
- independent_value: 2 of 2 after pinning, 0 of 2 before; null exits 1
- reachable: yes, on a pull request whose driver exceeds its bound or is red and was scoped out of `fast`; no Home Assistant path
- class: I3
- seam_rule_enumerates: partly: it meets baseline_refusal and its readers, but the lane also ends at exit 0 for a diff that draws no mutant, which prints neither phrase

## D11-s3-07: verify, low

- value: 42 of 100 production merges; 20 of the 73 that name at most one group and are no batch
- metric_definition: among the newest 100 production merges, those that name at most one group and no batch and move over 400 added plus deleted product lines
- method: v07_group_size.py: own numstat reading under five definitions, with groups and batches told apart by the merge's own text
- attacks: Is a merge a group? Not always: 23 of the 100 are batches. Without them 24 of 77, naming at most one group 20 of 73, so the share for groups is about 27 percent, not 42. Is the line count the contract's? Other readings: whitespace counted 42, added only 33, Python code lines without comments 27, divided by named groups 39. Window halves: newest 50 give 27, older 50 give 15, so it is rising or batch-heavy, not one outlier. Null, limit 10**6: 0. Read by no check? batch_build.py holds a batch to 3500 product lines, a different number for a different unit; 400 is read nowhere. Consequence: a larger review, nothing the house does. The sentence says "about", so low is right.
- reproduced: 42 of 100, median 226.5, largest 7195; with the planted 401-line merge 43; with limit 1000000 0
- independent_value: 20 of 73 (single-group merges); 42, 33, 27 and 39 of 100 under the other readings
- reachable: yes: every production merge on main; no Home Assistant path
- class: new: a limit stated in prose that no instrument reads; no class in bugclasses.json names it
- seam_rule_enumerates: partly: operations.py prints rows a reader judged by hand from the policy text, so it lists this one but cannot find a limit added later
