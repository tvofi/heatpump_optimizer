Fix done: f8b7297828f2790cb8e82fbf4f07e8d758a78987

Group R13-GATE-test-box, repairs after the review of 5ce30743b18e. Code: refs/heads/handoff-wip/r13-gate-test-box, fast-forward, three commits. BODY.md and TITLE.txt are beside this file. No pull request, no comment.

1. The base tip is read by its exact ref name.
2. Records live under testbox/<pr>/<head>/<n>; a record under the old name is refused.
3. The writer refuses a log naming the machine, /root, /srv, its repository or key, or its environment (NAME=value, or a value of 12 characters or more); the commit's author and committer are fixed. The paths and names go to ref_privacy's own grammar; it has no rule for environment values, so that one is in record.py.
4. Text: who sets up the key and the rule, when, and that the key's place is open. The body says the branch does not merge before step 4's design is approved.

Each of 1 to 3 had its self-test case red first.

Checks: record.py --self-test 145 of 145 (macOS with OpenSSL 4; Linux), policy_lint, structure, ref_privacy --check (Linux), selftest_wiring --check, --pr-body 0 errors. entities: 3 of 3533 failed, causes in BODY.md (host lacks zip; a check that fails on an unchanged base there; a start without SHLVL over ssh). prepr scoped: one refusal, ref_privacy on a host with uid 501, for a made-up temp path held by published commits of this branch.

Open:
- A box whose logs print paths under /srv or /root publishes no record until its service keeps them out.
- A shorter environment value standing alone is not seen.
- The mutation counts in the body are for 5ce30743b18e and were not run again.
- The review's two notes (a base other than main; macOS's own openssl) are not changed.
