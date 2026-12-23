head=80d94119ea65f630997a2ce6c6a209600090c0c2
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=9a4b3b2d268e733495ac3408dc3157e000219db4
run.sh rc=none (run.sh still running at 11:30 UTC; no rc)   MODE: SCOPED -- 10 script(s) run, 34 scoped out.
selftests rc=1 49 steps replayed in phase A (scoped selection, 51 selected: 49 run before app-approval/verdict-bus deferral, plus launch); 6 nonzero: throwaway-git-helper, prepr, open-pr, pr-args, beatd, update-pr; app-approval and verdict-bus NOT run (deferred until run.sh finished, which it had not)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES: (1) run.sh did not finish: it was still in tests/stress.py (run alone) at 11:27 UTC, after tests/features.py took 1697 s and tests/entities.py 1483 s; no run.rc was written, so the gate result is unknown. (2) throwaway-git-helper rc=1 is a REFUSE of a raw git init at tests/structure.py:4846 in the merged tree; not checked against main. (3) prepr, open-pr, pr-args, beatd, update-pr rc=1 are a replay fault: the replay did not write the selftest-scope.txt file the launch step reads, so no background self-test started; the corrected rerun (phase C) did not complete and left no rc. (4) Other seats' stress.py processes were on the box during this run, so any stress result is unsound. (5) harness_headers and HARNESS-TIME-BOUND were not reached.

== throwaway-git-helper: last 60 lines ==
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
REFUSE tests/structure.py:4846: subprocess.run(["git", "init", "-q", "-b", "trunk", str(root)],
throwaway_git: 1 raw git init or clone site(s) refused, 0 stale allow entries at HEAD
== prepr: last 60 lines ==
cat: /tmp/rt-jkanqprr/bg/prepr.pid: No such file or directory
cat: /tmp/rt-jkanqprr/bg/prepr.log: No such file or directory
== open-pr: last 60 lines ==
cat: /tmp/rt-jkanqprr/bg/open-pr.pid: No such file or directory
cat: /tmp/rt-jkanqprr/bg/open-pr.log: No such file or directory
== pr-args: last 60 lines ==
cat: /tmp/rt-jkanqprr/bg/pr-args.pid: No such file or directory
cat: /tmp/rt-jkanqprr/bg/pr-args.log: No such file or directory
== beatd: last 60 lines ==
cat: /tmp/rt-jkanqprr/bg/beatd.pid: No such file or directory
cat: /tmp/rt-jkanqprr/bg/beatd.log: No such file or directory
== update-pr: last 60 lines ==
cat: /tmp/rt-jkanqprr/bg/update-pr.pid: No such file or directory
cat: /tmp/rt-jkanqprr/bg/update-pr.log: No such file or directory
TOKENS input_tokens=300 output_tokens=65935 cache_creation_input_tokens=311933 cache_read_input_tokens=9290750 turns=149
METER started=2026-12-23T10:05:39Z finished=2026-12-23T11:29:08Z wall_s=5009 logs_bytes=547564 model=claude-haiku-5-5
