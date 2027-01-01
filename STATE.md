Ready: 0d53f2b9b1392e5b18a20da24684af9db5af6401

# ready-r13-freq-split: D16-s2-01 (#5209), handoff

Head on `handoff-wip/r13-freq-split-ready`: the repair ba491cec00 merged with main 4989674191b5, plus three test-only commits. No production line changed here. BODY.md and TITLE.txt are beside this file; TITLE and BODY answer for this head.

- Review (`probe/pre-t-review-hotfix-r13-freq-split`, request_changes, tests only): both repairs made; its delta review is due on this head.
  - `tests/features_surface.py` stub: 1479 of 1479 pass; with the watchdog's notice removed, 1 of 1479 fails. Carry: r13-hotfix-freq-split
  - `tests/features_actuation.py` check names no module of another seam: `tests/entities.py` 3533 of 3533 pass at this head; 765 of 765 in the script. With the three readers reverted, 1 of 765 fails. Carry: r13-hotfix-freq-split
- `tests/structure.py`, `tests/closure.py no-copies`, `tests/doc_claims.py`: pass.
- Scoped gate (34 scripts, against 4989674191b5): rc 0. The test repairs were committed while it ran, so it is not one run of this head; the three edited or refused scripts were run whole on the final text.
- Mutation table: `--pin-killed` 2 sites, 2 killed and pinned (committed); `--max 0` PASSED. No site left unnamed or unpinned.
- `closure.py check --partial` on fresh recordings of the two edited feature scripts: rc 0. Other scripts' closures not re-recorded.
- Builder's harness rerun here: wrong minutes to 0 in the four owned-mode arms, cooling 540 to 255, 0 stored values moved. The finder's harness was not rerun here (builder and reviewer both ran it).
- Body checks: `policy_lint.mjs --pr-body` 0 errors (red history UNCHECKED in this box), `carry_audit.py` 1 routed 0 unrouted, `preflight.sh 5209` clean.
- Licence box in BODY.md is ticked: no third-party work in the diff.
- `handoff-wip/r13-hotfix-freq-split` is still ba491cec00. main has since moved to 33fe6194ce6a (one file, `tools/ci/selftest_closures.json`); `git merge-tree` is clean, not merged.
