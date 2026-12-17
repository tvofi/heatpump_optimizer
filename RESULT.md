head=546f73e185372cc13fa6cea82455bba582a67785
target=546f73e185372cc13fa6cea82455bba582a67785
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=64288f24c1183e691897b98157054ddb3fc3f0e4
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 91 steps selected by selftest_scope.py (MODE: SCOPED -- 91 step(s) run) replayed at the merged tree, plus launch/unread; failed: owner-only-channel, self-tests-outside-seat, throwaway-git-helper, prepr (the other four first-pass failures, open-pr pr-args beatd update-pr, were my replay's missing selftest-scope.txt; re-run: all 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

owed-reds rc=0 (print only): 22 checks listed
NOTE: merge of origin/main was 'Already up to date' (MAIN is an ancestor of HEAD). stress ran alone inside run.sh but my replay2 (prepr etc.) overlapped it; run.sh rc 0 regardless.
NOTE: the failing self-tests were not re-run on main, so whether they pre-exist there is not measured.

=== owner-only-channel (rc 1), last 60 lines ===
ok   P1-P3: the grader's owner-only block ran and holds no FAIL
ok   P1-P3: a public round dispatches no seat of an owner-only dimension
ok   P1-P3: nor does a box run
ok   P1-P3: a box row naming an owner-only seat stops the round before Prepare
ok   P1-P3: a run handed a private root dispatches the owner-only seats and nothing else
ok   P1-P3: nothing a seat replied is in the return value or a log line
ok   P1-P3: a seat that throws, then returns nothing, is retried once
ok   P1-P3: a red probe stops the run before any seat
ok   P1-P3: null control: the same dimension with the flag removed is dispatched
ok   P1-P3: null control: the same canary under a D15 seat
ok   P1-P3: the public verification pass refuses a register holding an owner-only finding
ok   P1-P3: a private root with args.file, inside the checkout, or with no owner-only dimension is refused
ok   P1-P3: a run handed a private root verifies and judges the owner-only dimensions and nothing else
ok   P1-P3: a verifier or judge that throws leaves a fixed sentence and no reply text
ok   P1-P3: null control: with the dimension out of the set the same finding reaches the judge
ok   P4: check refuses a JUDGE.json holding the canary under an owner-only id, without the id or the nonce
ok   P4: fold refuses the round and leaves the ledger byte-identical
ok   P4 null: the same canary under a D15 id is folded into the ledger, and check passes
ok   P5: in owner-only mode the shim refuses each of 20 write spellings itself, and the real gh is never started
ok   P5: a read still passes in that mode (the mode is no blanket refusal)
ok   P5 null: with the mode unset the same write reaches the stub gh, the canary with it
ok   P5b: every file the sibling command returns is an arm here or named as no writer, and every arm is still returned
ok   P5b: tools/pr/app_push.sh stops on its own fail-closed line before any call, in the launcher's environment
ok   P5b null: tools/pr/app_push.sh with a throwaway identity directory no longer stops on that line (the refusal is the absent key's)
ok   P5b: tools/pr/app_comment.sh stops on its own fail-closed line before any call, in the launcher's environment
ok   P5b null: tools/pr/app_comment.sh with a throwaway identity directory no longer stops on that line (the refusal is the absent key's)
ok   P5b: tools/pr/app_approve.sh stops on its own fail-closed line before any call, in the launcher's environment
ok   P5b null: tools/pr/app_approve.sh with a throwaway identity directory no longer stops on that line (the refusal is the absent key's)
ok   P5b: tools/audit/seat/body_patch.sh stops on its own fail-closed line before any call, in the launcher's environment
ok   P5b null: tools/audit/seat/body_patch.sh with a throwaway identity directory no longer stops on that line (the refusal is the absent key's)
ok   P5b: tools/audit/seat/bus.sh stops on its own fail-closed line before any call, in the launcher's environment
ok   P5b null: tools/audit/seat/bus.sh with a throwaway identity directory no longer stops on that line (the refusal is the absent key's)
ok   P5b: tools/release/stamp.py refuses a deploy key it cannot read, before any git or ssh call
ok   P5b null: tools/release/stamp.py's push-key rule passes a throwaway mode-600 key (the refusal is the absent key's)
ok   P7: the guard refuses an owner-only finding id in a ref name, quoting neither the id nor the nonce
ok   P7: the guard refuses an owner-only finding id in a message, quoting neither the id nor the nonce
ok   P7: a comment or pull-request body holding the id is refused by its line
ok   P7 null: the same canary under a D15 id passes the guard, and so do the owner-only dimension's name and seat id
ok   P7 null: a guarded push whose commit message carries the canary under a D15 id lands on the scratch origin
ok   P7: the same push with the owner-only id is refused by the guard, and no ref of the scratch origin holds it
ok   P10: owner-only seat: the canary seat is refused, no pair written, no twin path printed
ok   P10: owner-only estimate: a pair naming the canary seat is refused before any report is read
ok   P10: owner-only null: the same seat with the flag removed is admitted and its twin path printed
ok   P10: owner-only null: a D15 seat of the committed scopes is admitted beside an owner-only dimension
FAIL SCOPES null: the planned shape (five seats over four steps and five sources, an empty file universe, owner_only) passes check_scopes -- sures_recorded/tests/typing_ruler.py.json
   in no universe and not excluded: tests/closures_recorded/tests/validate.py.json
   in no universe and not excluded: tests/closures_recorded/tests/wood_advisor.py.json
ok harness citations: 0 harness(es) implementing a brief's rule the brief does not cite

ok   SCOPES: a planted overlap on the source axis is refused by the cell it names
ok   SCOPES: a planted orphan on the source axis is refused by the cell it names
ok   SET: the four readers of scopes.json's owner_only return one set over one table (true alone declares)
RESULT arms=48 failed=1
OWNER-ONLY CHANNEL BROKEN: SCOPES null: the planned shape (five seats over four steps and five sources, an empty file universe, owner_only) passes check_scopes

=== self-tests-outside-seat (rc 1), last 60 lines ===
ok D3 mode=cells seats=3 universe=209 [s1:12f/32050loc, s2:18f/18850loc, s3:179f/61226loc]
ok D4 mode=cells seats=3 universe=18 [s1:18f/24536loc, s2:18f/24536loc, s3:18f/24536loc]
ok D5 mode=cells seats=10 universe=1091 [s1:17f/0loc/0u, s2:453f/0loc/0u, s3:64f/46306loc/0u, s4:63f/65820loc/0u, s5:93f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:187f/0loc/0u, s9:73f/0loc/0u, s10:42f/0loc/0u]
ok D6 mode=files seats=11 universe=426 [s1:15f/0loc/0u, s2:111f/0loc/0u, s3:127f/91993loc/0u, s4:1f/20133loc/0u, s5:165f/0loc/0u, s6:1f/0loc/0u, s7:2f/0loc/0u, s8:1f/0loc/0u, s9:1f/0loc/0u, s10:1f/0loc/0u, s11:1f/0loc/0u]
ok D7 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4970loc, s2:6f/4970loc, s3:6f/4970loc]
ok D9 mode=cells seats=3 universe=127 [s1:127f/112126loc, s2:127f/112126loc, s3:127f/112126loc]
ok D10 mode=cells seats=3 universe=148 [s1:148f/112126loc, s2:148f/112126loc, s3:148f/112126loc]
ok D11 mode=cells seats=3 universe=1714 [s1:1714f/0loc, s2:1714f/0loc, s3:1714f/0loc]
ok D12 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
ok D17 mode=cells seats=3 universe=133 [s1:133f/91993loc, s2:133f/91993loc, s3:133f/91993loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
ok D0 mode=cells seats=3 universe=3 [s1:3f/22896loc, s2:3f/22896loc, s3:3f/22896loc]
ok D1 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
FAIL D2 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/arbiter_record.py', 'M3', None)
ok D3 mode=cells seats=3 universe=209 [s1:12f/32050loc, s2:18f/18850loc, s3:179f/61226loc]
ok D4 mode=cells seats=3 universe=18 [s1:18f/24536loc, s2:18f/24536loc, s3:18f/24536loc]
ok D5 mode=cells seats=10 universe=1091 [s1:17f/0loc/0u, s2:453f/0loc/0u, s3:64f/46306loc/0u, s4:63f/65820loc/0u, s5:93f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:187f/0loc/0u, s9:73f/0loc/0u, s10:42f/0loc/0u]
ok D6 mode=files seats=11 universe=426 [s1:15f/0loc/0u, s2:111f/0loc/0u, s3:127f/91993loc/0u, s4:1f/20133loc/0u, s5:165f/0loc/0u, s6:1f/0loc/0u, s7:2f/0loc/0u, s8:1f/0loc/0u, s9:1f/0loc/0u, s10:1f/0loc/0u, s11:1f/0loc/0u]
ok D7 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4970loc, s2:6f/4970loc, s3:6f/4970loc]
ok D9 mode=cells seats=3 universe=127 [s1:127f/112126loc, s2:127f/112126loc, s3:127f/112126loc]
ok D10 mode=cells seats=3 universe=148 [s1:148f/112126loc, s2:148f/112126loc, s3:148f/112126loc]
ok D11 mode=cells seats=3 universe=1714 [s1:1714f/0loc, s2:1714f/0loc, s3:1714f/0loc]
ok D12 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=126 [s1:126f/91993loc, s2:126f/91993loc, s3:126f/91993loc]
ok D17 mode=cells seats=3 universe=133 [s1:133f/91993loc, s2:133f/91993loc, s3:133f/91993loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
   D16 and D17 arms: 5/5 held
   coverage arm drop D10's universe: refused=True names ['custom_components/heatpump_optimizer/py.typed']=True
   coverage arm strip tests/ and blueprints/ globs: refused=True names ['tests/closure.py', 'blueprints/automation/notifications.yaml']=True
   coverage arms dead/unreasoned exclusion: refused=True/True
   coverage arm exclude a covered path: refused=True; null control custom_components/heatpump_optimizer/optimizer.py covered=True
   harness-citation arms: True, null True
   harness-citation arm over 19 briefs: True
   ledger arms: live True, cap refused True, line refused True/True/True/True; D5 at its cap True, one under refuses s8 True
   D5 comment-line arms: plant measured True, outside refused True, D6 null refused True, no line refused True, narrow refused True, unstatic refused True
   default verdict: live False, no D10 refused True, uncited refused True
   default invocation: live rc=1, blueprints dropped rc=1
   yardstick records: covered=False, refused without the exclusion=False
   evaluation arms: 68/68 held; --round 1 rc=1; --open-cards rc=2, marked rc=0, unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']
   population arms: 28/28 held
SELF-TEST FAILED (accepted: owned twice False, unowned False; coverage arms {'null control: the live D16 and D17 pass': True, 'a D16 block owned by two seats is refused': True, 'a D17 seat emptied leaves its cells unowned': True, 'a D17 kind the enumerator does not print is refused': True, 'a prefix the enumerator prints and no D17 seat owns is refused': True, "drop D10's universe": True, 'strip tests/ and blueprints/ globs': True, 'exclude a covered path': True, 'an exclusion naming nothing': True, 'an exclusion with no reason': True, 'null control: optimizer.py covered': True, 'a harness the brief does not cite is refused': True, 'null control: the brief citing it passes': True, "every brief's name in a harness header is read": True, 'the hermetic caps differ from the committed scopes in max_units alone': True, 'a D5 seat exactly at its cap passes': True, 'a D5 cap one under its largest seat refuses that seat by name': True, 'null control: the live D5 and D6 pass the cap and the line': True, 'a seat over ledger.max_units is refused by name': True, 'a classified path in neither universe nor static is refused': True, 'a static path in the universe is refused': True, 'a static entry naming nothing is refused': True, 'a static entry with no reason is refused': True, "the verdict's plant in .claude/workflows/ is a D5 unit": True, 'a comment carrier in neither D5 universe nor static is refused': True, 'null control: a document in neither D6 universe nor static is still refused': 

=== throwaway-git-helper (rc 1), last 60 lines ===
  ok   refused: a subprocess git init
  ok   refused: a runner that never spells git
  ok   refused: a runner over a command list
  ok   refused: a bare init
  ok   refused: a shell init
  ok   refused: a shell init through -C
  ok   refused: a git binary in a variable
  ok   refused: an init in a dev/audit harness
  ok   refused: a subprocess clone
  ok   refused: a runner clone that never spells git
  ok   refused: a shell clone
  ok   refused: a JS clone
  ok   refused: a positional list clone (the #2054 review's K2)
  ok   refused: a list clone with --depth
  ok   refused: execFileSync clone
  ok   refused: a shell clone through a git variable
  ok   refused: a shell clone after a global option
  ok   refused: a list clone after -c options
  ok   refused: a shell clone after -C and -c
  ok   passes: the helper call
  ok   passes: the shell helper call
  ok   passes: a comment naming git init
  ok   passes: a config-flow step named init
  ok   passes: a dunder init
  ok   passes: the clone helper call
  ok   passes: prose about a clone
  ok   passes: a directory named clone
  ok   passes: a clone carrying the local layer inline
  ok   passes: round evidence
  ok   passes: the archive
  ok   an allow entry excuses only its own file
  ok   an allow entry that matches nothing is reported stale
  ok   the env drops every repository-local variable and every inherited config pair
  ok   the env keeps what is not git's
  ok   init returns the env
  ok   a non-empty file as the global config fails git init (null control); the env's path inits
  ok   git reads auto-maintenance off, and gc.auto 0, through the env
  ok   a caller WITHOUT the env still reads both off: the repository's own config
  ok   null control: an inherited -c maintenance.auto=true outranks both layers, which is why the env drops it
  ok   the env survives the same hostile parameters, once rebuilt from them
  ok   a clone writes both keys into its own config, and returns the env
  ok   throwaway_git_environ: a call passing no env= reads auto-maintenance off under an inherited -c maintenance.auto=true, and os.environ is restored after the block
  ok   the shell twin's throwaway_git_env sets exactly the same GIT_ variables
  ok   null control: without the env, git reads the host's global and XDG config and the inherited global; and the env's own path cannot be created
  ok   each side's GIT_CONFIG_GLOBAL is a path under its own regular file, which no process can create, and git there reads no host, XDG or inherited global key
  ok   a file named by an inherited _HPO_EMPTY_GITCONFIG or GIT_CONFIG_GLOBAL is never written
  ok   a python and a shell process that built the env leave nothing in TMPDIR
  ok   the shell twin's init writes both keys and leaves the caller's shell untouched
  ok   the shell twin's clone writes both keys and leaves the caller's shell untouched
throwaway_git self-test: 49 checks, 0 failed
REFUSE tests/closure.py:5226: for argv in (["init", "-q"], ["add", "-A"],
throwaway_git: 1 raw git init or clone site(s) refused, 0 stale allow entries at HEAD

=== prepr (rc 2, 601 passed 7 failed), FAIL lines ===
  FAIL and the refusal quotes mutant_run's own reason (got 0, wanted 1)
  FAIL a check killing every mutant of the added lines passes (null control) (got 1, wanted 0)
  FAIL the same check under MUTANT_IN_PLACE=1 runs in the checkout and passes (got 1, wanted 0)
  FAIL a command killing nothing reports its survivors, report only (got 1, wanted 2)
  FAIL a tree with no raw repository build passes the raw-git check (null control) (got 1, wanted 0)
  FAIL and the ok line is the check's own, so it ran (got 0, wanted 1)
  FAIL and the refusal names the file, the line and the helper (got 0, wanted 1)

=== structure.rc 0 / policy 0 / brief 0 / closure 0: no output needed

TOKENS input_tokens=379 output_tokens=73311 cache_creation_input_tokens=381617 cache_read_input_tokens=17155673 turns=196
METER started=2026-12-17T22:09:12Z finished=2026-12-17T23:26:37Z wall_s=4645 logs_bytes=2907745 model=claude-sonnet-5-5
