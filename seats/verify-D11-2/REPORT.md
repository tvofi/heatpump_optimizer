# verify-D11-2: votes on 13 findings

Counts: verify 10, weaken 3, refute 0, unresolved 0.

Baseline 9b111749abb5, 4-core cloud box. Each harness's header says how to run it; its output is the `.log` of the same name (`v1_*` are the finders' harnesses re-run). `v_mut.py` and the live mutation re-run print into `chain.log`.

One fault seen twice: D11-s4-04 with D11-s5-03; D11-s4-05 with D11-s5-01 and D11-s5-02. D11-s4-02, -06 and D11-s5-04, -05 go away if the unused tools are deleted.

Not done: the 909-site census of D11-s4-05 was not re-run in full; of D11-s5-01/-02's tables 190 sites on 17 quick instruments were (0 disagree). My first v_wiring.py run hit a 200 s limit and was run again without one; my first v_eight_row_unread.py used /dev/full as a state file, hung on reading it, was stopped and its arm replaced.

## D11-s4-01: weaken, medium

- Metric: of 6 failure modes (PUT 502, PUT without effect, one transient 502, merge and PUT both fail, SIGTERM, SIGHUP), those ending exit 0 with the stored enforcement not active
- Finder's harness: 2 (null 0, perturbed 0, sigterm_left_disabled 1)
- My number: 3 of 6 failure modes exit 0 with the ruleset disabled; 4 of 6 print `restored to active` while it is disabled; null 0
- Method: v_agy.py: run_admin_merge with its own default_run, a gh executable on PATH that keeps the ruleset state in a file; only the three network pre-condition readers and the reviews reader replaced
- Attacks: Fault stands and is wider than claimed: one transient 502 suffices (the PUT is sent once), and when the merge also fails the ABORTED line says `ruleset restored to active` with it disabled (exit 1). SIGTERM and SIGHUP leave it disabled too, with a signal status. Leave-one-out: drop either finder arm, the other still shows it. Severity: a house meets nothing. A developer meets main without its ruleset until someone reads stderr. What limits it today: CRITICAL is printed on stderr in the PUT modes; it needs a failed PUT or a signal in a window of seconds; standing-merge.md retires this path at the round 13 cutover (VERSION reads 12.0.0), no script starts it, CI runs only its self-test. The tool does not itself refuse after the cutover, so the path is still open by hand. Not measured: how often the PUT fails on GitHub, or the live ruleset. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: By hand only, in the development process; no Home Assistant path. No tool calls it; standing-merge.md names it as retiring
- Class: N-swallowed-failure. Seam rule: Yes, over-inclusive: 6 files. Ruleset PUTs by literal URL are only this tool's two; tools/ci/ruleset_cutover.py also PUTs (through a RULESET constant) and, read not run, reads back and refuses with status 2

## D11-s4-02: weaken, low

- Metric: arms (of 3) for which the shipped tool prints skip/scoped/full as its header states
- Finder's harness: 0 of 3 (exit 0; 3 of 3 by id)
- My number: 0 of 3 at the baseline, exit 0; 3 of 3 on a commit whose only change is `decide` moved to index 2
- Method: v_a1.py: the tool unedited, the workflow perturbed; also lists the closure-scope steps that write `case=`: index 10 only, where steps[2] is `laneskip`
- Attacks: Stands. The cause is the index and nothing else: moving the step repairs the output with the tool untouched. Severity low: nothing starts it and no page names it, and a person who runs it reads `<none derived>` three times, so it gives no false answer, only no answer with status 0. Same root as D11-s4-04 (no self-test). Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: By hand only; no caller, no Home Assistant path
- Class: N-instrument-locator (nearest; the mechanism is a stale index). Seam rule: Yes: 2 hits, this tool and an unrelated data index in tests/features.py; a looser spelling search adds no other workflow read

## D11-s4-03: verify, medium

- Metric: checkout shapes (of 4) whose HEAD differs after `beatd.py --self-test --no-mutants`, all cases
- Finder's harness: moved_behind 1, failed 1; null 0; dirty 0; perturbed 0
- My number: 2 of 4 checkout shapes moved (detached, and clean branch, behind main); 0 for own commit, 0 at origin/main
- Method: v_beat.py: shipped command line in private clones, HEAD and reflog read after
- Attacks: Stands with the full command, not only case 2. On a branch it runs `checkout -B`, so the branch tip moves. No commit is lost: a tree with its own commit or a dirty file is held. It is not fully silent: 1 of 125 checks fails (the SIGTERM case), but the message does not name the move. CI and pull-request heads with own commits are safe; the exposed shape is a clean tree pinned to a baseline or review SHA, which is what finder and verifier seats use, and everything measured there afterwards is at another commit. beatd.py:918 sets once=True in one case for exactly this reason, so the hazard is known in the file and missed in the other cases. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, in the development process: any seat running the self-test in a clean checkout behind origin/main. No Home Assistant path
- Class: new (self-test with a side effect on the checkout it runs from). Seam rule: Yes, a superset: it lists every beat the self-test starts; those without --once are the exposed ones

## D11-s4-04: verify, medium

- Metric: executables directly under tools/audit/seat whose code holds no self-test word and that no other file controls; and planted bare files --check passes
- Finder's harness: 5 (perturbed 4; wiring exit 0 planted bare, 1 planted unwired)
- My number: 8 over the whole directory of 143 executables: these 5 and the 3 of D11-s5-03; 3 of 3 planted bare files (.py, .sh, .mjs) pass --check
- Method: v_wiring.py: own text and ast reader over code without comments; 13 bare files, minus 5 (plan_phases.py, r10_bash_kill_hook_drive.py, remerge_main.sh, unread.py, wt_sync.sh) the finders' tables drive through a control in another file
- Attacks: Stands. Live control: a planted unstarted `_mutants.py` is refused (exit 1), so the check runs. The gap is partly a stated limit: the tool's header says its universe is files that mention a self-test; dev/audit/README.md claims more (`each carries --self-test`). Of the five, nightly_ha_local.sh is started by batch_build.py and autofix_statuses.sh is indexed; the other three are unused. D11-s4-02 shows a real breakage it let through. The same fault as D11-s5-03, seen from the other half of the directory. I relied on the finder's control map for the 5 excluded files. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, in the development process (selftest_wiring runs in governance.yml); no Home Assistant path
- Class: new (instrument without a control, outside the wiring check's universe). Seam rule: Over-inclusive by text: it also lists files whose control sits in another file, and it reads a comment as a self-test; it does contain all 8

## D11-s4-05: verify, medium

- Metric: share of a random sample (seed 1313) of `raise` and `return <nonzero>` sites in the a-o Python instruments whose neutering leaves --self-test at exit 0
- Finder's harness: 6 of 6 survive; null 0; with the added assertion 5
- My number: 13 of 40 sampled sites survive (33 %; 10 of 35 with the worst tool dropped) against the claimed 381 of 909 (42 %)
- Method: v_mut.py: own ast enumerator and mutator, live runs, 78 of 93 tools whose commented-only edit is green within 15 s; 0 timeouts
- Attacks: Stands. The sample is consistent with the claimed share (95 % interval about 19-49 %); it covers Python only and quick self-tests only. I did not re-run the 909-site census, so 381 itself is not reproduced. Each refusal works today: this is a missing control, so the harm needs a later edit that breaks one. No other test executes the five tools named (looked up, not run). Some survivors are messages on a path that still ends non-zero further on. Production mutation the self-test misses: handoff_push.sh:146, `exit 1` -> `exit 0` on `code head is not under`. Same fault as D11-s5-01 and D11-s5-02, other half of the directory. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, in the development process; needs a later regression to hurt; no Home Assistant path
- Class: I1. Seam rule: Yes for its own cells: sites.py lists the sites; it stops at a-o and the other half is D11-s5-01/-02

## D11-s4-06: verify, low

- Metric: kinds of failed API read after which the script counts 0 while rows are missing or the predictor got the wrong --base
- Finder's harness: 3 of 4 (null 0, perturbed counts 1)
- My number: 3 of 4 failure kinds uncounted, exit 0: two judge against origin/main instead of the merge parent, one prints 0 of 4 rows
- Method: v_replay.py: two pull requests of two commits, gh and the predictor as shims, the --base of each call logged
- Attacks: Stands; the wrong base is now measured, not only read. The commit listing's own error does reach stderr, so that arm is not fully mute. No caller and no page, so low. Goes away if the script is deleted under D11-s4-04. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: By hand only; no caller, no Home Assistant path
- Class: N-swallowed-failure. Seam rule: Yes: 4 lines holding the 4 reads, one counted

## D11-s5-01: verify, medium

- Metric: share of a random sample of nonzero or conditional `return` sites in main/run of the p-z Python instruments whose neutering leaves --self-test at exit 0
- Finder's harness: 67 of 103 from the recorded table; live re-run 22 of 22 exit survivors on 17 instruments; packet_exit 2 of 2, null 0 of 2; perturbed site 2342 killed
- My number: 20 of 30 sampled sites survive (67 %; 17 of 25 with the worst tool dropped)
- Method: v_mut.py EXIT arm (own enumerator, live); v_live_vs_table.py compares the finder's driver re-run live over 190 sites with its table: 0 disagree
- Attacks: Stands. classes.py only classifies stored tables, so its 67 proves nothing alone; the live re-run does. Many survivors are usage-error `return 2` lines of little consequence. The one that matters is review_packet.py:2342, `return 1 if refusals else 0` -> `return 0`: bus.sh then goes on with 2 of 2 refused heads. That needs a later regression; the exit is right today. Same fault as D11-s4-05. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, in the development process: bus.sh and body_push.sh act on review_packet.py's status; no Home Assistant path
- Class: I1. Seam rule: Yes for p-z; the a-o half is D11-s4-05

## D11-s5-02: verify, medium

- Metric: share of a random sample of `raise` sites in an except handler or under a returncode/rc test, p-z Python instruments, whose neutering leaves --self-test at exit 0
- Finder's harness: 74 of 114 from the recorded table; live re-run 17 of 17 read survivors on 17 instruments; perturbed sites 152 and 174 killed
- My number: 22 of 30 sampled sites survive (73 %; 17 of 23 with the worst tool dropped)
- Method: v_mut.py READ arm (own enumerator, live)
- Attacks: Stands. Some survivors still stop one line later with another exception, since the value they guard is unusable, so the harm is smaller than the count. Production mutation: roster_sync.py:152, `raise Refuse(...)` -> `pass`, after which a failed command's output is read as an answer. The refusals work today. Same fault as D11-s4-05. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, in the development process; needs a later regression; no Home Assistant path
- Class: I1. Seam rule: Yes for p-z Python; a-o is D11-s4-05

## D11-s5-03: weaken, low

- Metric: executables directly under tools/audit/seat with no self-test word in code, no control elsewhere and no starter
- Finder's harness: 3 files (planted 2); r9 modes reaching a verdict 1 of 5, repaired 2 of 5
- My number: 3 of the 8 bare executables; verify_eight.py without arguments exits 2, `no matching inventory sites`; 3 of 3 planted bare files pass --check
- Method: v_wiring.py over the whole directory; v_eight_row_unread.py for the dead defaults
- Attacks: Facts stand. Weakened because these three are one-shot tools no code and no page starts, and the two broken ones say so when run (exit 2 or 1), so nobody is misled. The gap in selftest_wiring.py that makes this medium is D11-s4-04, the same fault; joined, medium is that one's. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: By hand only; no caller, no Home Assistant path
- Class: new (as D11-s4-04). Seam rule: Yes for p-z; the same rule over a-o gives D11-s4-04

## D11-s5-04: verify, low

- Metric: exit status of the verify_eight.py command line for one live site when a real tests/features.py hangs, crashes, passes or fails
- Finder's harness: exit 0, `killed 1 survivors 0` on a timeout; clean answer: exit 1, survivor 1
- My number: hang: exit 0, killed 1; crash: exit 1, survivor 1; clean: 1; real FAIL: 0
- Method: v_eight_row_unread.py: real processes in a private clone, only the 2400 s limit shortened to 2 s
- Attacks: Stands with real processes instead of a mocked subprocess. Both directions are wrong: a hang is a kill, a crash a survivor. The output line does carry RUNERROR. Low: no caller, and its default sites no longer exist, so it does nothing without arguments. Goes away with D11-s5-03. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: By hand only with an explicit site; no Home Assistant path
- Class: I1. Seam rule: Yes: one line, and no other seat tool uses that marker

## D11-s5-05: verify, low

- Metric: failed-read arms for which the row_position.py command line prints a content class with exit 0
- Finder's harness: 2 of 2
- My number: 2 of 2: gh failing -> no-merge-verdict, unknown SHA -> row-AFTER-verdict, both exit 0; answered read -> row-before-verdict
- Method: v_eight_row_unread.py: the command line with a gh executable on PATH over a real delivery row
- Attacks: Stands through the command line, not only classify(). If gh fails altogether the first `pr list` read crashes, so only a partial failure or a missing object reaches this. A census nobody starts: low. Goes away with D11-s5-03. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: By hand only; no caller, no Home Assistant path
- Class: N-silent-zero. Seam rule: Partly: the pattern finds the sh() helper, not the rc() helper whose status 128 is the second arm

## D11-s5-06: verify, low

- Metric: escalations over 6 consecutive unread tallies on one key
- Finder's harness: 0 of 5 unwritable, 3 of 5 writable
- My number: 0 of 6 with a directory at the state path, 0 of 6 on a full disk (ENOSPC), 4 of 6 writable
- Method: v_eight_row_unread.py: unread.tally with two other ways for the write to fail
- Attacks: Stands. Rarely met: the file lies in the clone's git directory, and a seat that cannot write there can hardly fetch either; a full disk is the plausible case. Each pass still prints an `unread (1 of 3)` line. The other user, tests/ci_ratchet.py, derives its count from the push window and is not affected. The docstring owns restarting on an unreadable file, but says nothing of a failed write. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, narrowly: review_packet.py ci_facts on a clone whose git directory cannot be written; no Home Assistant path
- Class: N-swallowed-failure. Seam rule: Yes: one call site, review_packet.py:370, and two docstrings

## D11-s5-07: verify, medium

- Metric: of 4 refusals in train.sh deleted one at a time, those after which `train.sh --self-test` exits 0
- Finder's harness: self-test exit 0 with the guard deleted, 2 with the arm repaired; children under a live pid 0 unedited, 1 without the guard
- My number: 3 of 4 deleted refusals leave the self-test green (live pid, --repo, --state-dir); the absent-venv one turns it red; null green
- Method: v_train.py: one clone per mutant, no network
- Attacks: Stands and is wider than claimed: arm 1 is vacuous for the same reason, as /dev/null is no regular file and `queue file not found` answers first. Production mutation: train.sh:511, the live-pid `die` deleted. The guard itself works today, and by its text merge_train.py's repository lock is a second stop (read, not run), so a second train needs two regressions. Medium under D11's scale: a detector with no live control, one that prints `5 refusals shown`. Counts, not timings: load1 1.4-4.5 during the runs, thread_factor 1.0.
- Reach: Yes, in the development process: governance.yml runs this self-test and the train is the standing merge path; no Home Assistant path
- Class: I1. Seam rule: Yes: 3 arms, 2 of them vacuous on --queue /dev/null; the unknown-argument arm was not mutated
