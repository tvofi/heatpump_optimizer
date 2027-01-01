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
