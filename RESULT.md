head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
VERDICT: RUNNING after step 11 of 145
000 -  | SKIP | uses actions/checkout (runner action, not a command)
001 -  | SKIP | uses actions/setup-node (runner action, not a command)
002 scope Choose the self-tests this diff reaches | rc=0 | 0s  expr-to-empty: inputs.selftests
003 strace Install strace for the read-set measurement | SKIP | trace-only (push to main); not run here
004 launch Start the five slowest self-tests beside the rest of the job | rc=0 | 0s if treated as true: ${{ !cancelled() }}
005 policy-lint-mutants Refuse a corpus or record-mode check that survives its own d | rc=0 | 214s scope gate policy-lint-mutants true
006 fragment-check Show the fragment check refusing its own perturbation | rc=0 | 0s scope gate fragment-check true
007 lane-skip-decision Show the lane-skip decision refusing every unsafe skip | rc=0 | 0s scope gate lane-skip-decision true
008 probe-bridge Show the probe bridge deriving the reference and refusing wi | rc=0 | 0s scope gate probe-bridge true
009 plan-public Show the plan page stager refusing a page it may not publish | rc=0 | 1s scope gate plan-public true
010 outside-intake Show the outside intake owing, answering once and refusing i | rc=0 | 11s scope gate outside-intake true
011 bottleneck-alert Show the bottleneck alert tripping each rule once and silent | rc=0 | 0s scope gate bottleneck-alert true
