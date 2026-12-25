head=4b2eda90475e01b3c45ff1b0e2cf37453fc00cc3
target=4b2eda90475e01b3c45ff1b0e2cf37453fc00cc3
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=i
scope: selftest_scope select --base dc1c212439389e7d4ab7e29e49026b847fb2b64c --head HEAD -> MODE: SCOPED, 87 step(s) run; part i = even-numbered steps of the 87, scope and launch run first
command fragment-check rc=0 seconds=3
command probe-bridge rc=0 seconds=0
command toolchain rc=0 seconds=1
command session-yield rc=0 seconds=12
command finder-overlap rc=0 seconds=2
command corpus-mirror rc=0 seconds=161
command loop-ledger rc=0 seconds=38
command comment-poster rc=0 seconds=0
command app-push rc=0 seconds=73
command merge-main-bot rc=0 seconds=1
command dependency-graph-census rc=0 seconds=0
command machinery-ratchet rc=0 seconds=11
command merge-fast-path rc=0 seconds=0
command temp-or-machine-path rc=0 seconds=0
command push-names-the-host rc=0 seconds=57
command selftest-wiring rc=0 seconds=0
command critical-path-and-flow rc=0 seconds=1
command regret-oracle rc=0 seconds=59
command cloud-dispatcher rc=0 seconds=19
command obligations-ledger rc=0 seconds=4
command post-merge-bookkeeping rc=0 seconds=6
command topic-grammar rc=0 seconds=0
command handover-prompt rc=0 seconds=0
command moved-path-reader rc=0 seconds=0
command open-driver rc=0 seconds=1
command round-closeout rc=0 seconds=1
command review-packet rc=0 seconds=5
command roster-editor rc=0 seconds=43
command roster-sync-reconciler rc=0 seconds=3
command gh-call-log-shim rc=0 seconds=15
command outside-contract rc=0 seconds=6
command beat-job-rows rc=0 seconds=93
command hooks-setup rc=0 seconds=207
command throwaway-git-helper rc=0 seconds=0
command carry-check-and-the rc=0 seconds=0
command ci-prelude rc=0 seconds=0
command gantt-and-verdict-audit rc=0 seconds=33
command mutant-router rc=0 seconds=0
command ci-predictor rc=0 seconds=275
command open-pr rc=0 seconds=0
command beatd rc=0 seconds=0
command selftest-scope rc=0 seconds=16
command verdict-bus rc=1 seconds=205
command unread rc=1 seconds=0
NOTE unread rc=1 is the bg-status check: it reads only the detached self-tests this part's own steps waited on; the other part's waiters are not run here, so it is expected to report UNREAD names for them.
VERDICT: FAIL (verdict-bus rc=1; unread rc=1 as explained)

FAIL extracts:
== verdict-bus (<scratch>/p-i/out/logs/024-verdict-bus.log)
    |   FAIL null control: a dead holder's lock is taken over and released (P354)
    |   ok   a signed verdict moved to another pull request does not post
    |   ok   a signature over another tree does not post
    |   ok   round 1's nonce does not count at another head
  last 40 lines:
    | error: src refspec verdict/7 does not match any
    | error: failed to push some refs to '<runner-temp>/origin.git'
    |   ok   and dispatches once the group's carries name the pull request (P310, the null control)
    |   ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
    |   ok   null control: the same line under another group's head ref is still refused
    |   ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
    |   ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
    |   ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
    |   ok   watch --once under a live watcher's lock refuses and names its pid (P102)
    |   ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
    |   ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
    |   ok   ... its first line the contributor's, with the provenance line and the fork's evidence
    |   ok   ... under a dispatch record whose reviewer is outside:<login>
    |   ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
    |   ok   ... and the throwaway worktree of main is gone
    |   ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
    |   ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
    |   ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
    |   ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
    |   ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
    |   ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
    |   ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
    |   ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
    |   ok   adopt refuses a blocked verdict, moving nothing
    |   ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
    |   ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
    |   ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
    |   ok   adopt refuses an evidence path with a space, moving nothing
    |   ok   adopt refuses a body main's policy_lint refuses, moving nothing
    |   ok   adopt refuses a body main's carry_audit refuses, moving nothing
    |   ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
    |   ok   adopt refuses a head branch name a shell would expand, moving nothing
    |   ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
    |   ok   adopt-from-main refuses to run from a tree that is not the main it was handed
    |   ok   adopt refuses when main holds no outside contract, moving nothing
    |   ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
    | bus self-test: 276 checks, 1 failed
== unread (<scratch>/p-i/out/logs/zz-unread.log)
  last 40 lines:
    | UNREAD pr-args: no step read its status
    | UNREAD prepr: no step read its status
    | UNREAD update-pr: no step read its status
    | bg_unread: 5 started, 3 unread
