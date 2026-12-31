Fix done: 91b173c6df060aded9ee56a11531e6444e4cacad

Head pushed to handoff-wip/r13-wave-check-bridge. No pull request.

- Changed file: tools/policy/check-wave-script.mjs, the two named rows only.
- Both ends, changed checker: main's audit-find.js 339 passed, 0 failed; a checkout of 558d111d6a with the changed checker copied in, 339 passed, 0 failed. (The brief's 383 counts the branch's own checker, which has more rows.)
- Old checker on the branch: 337 passed, 2 failed, the two named rows.
- Planted faults: one or more per row and form, each turns its row red (table in BODY.md).
- git merge-tree with 558d111d6a: conflict in the two rows' hunks only; taking the branch's side of both equals the branch's checker byte for byte. The branch's text wins.
- brief_lint rc 0; policy_lint --budgets rc 0; tests/structure.py passed; prepr.sh rc 0, scoped (its log says the code steps were skipped, so it wrote no receipt).
- The first prepr run predicted a red on governance / wave-script: this clone lacked the v6.5.0 tag, so agreement_py.py's git describe failed. git fetch --tags repaired it; the rerun is rc 0.
- Red check history of main..head was not read in this box.
