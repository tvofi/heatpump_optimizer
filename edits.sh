#!/usr/bin/env bash
# Proposed roster edits for what m4-group-proof found done on main 5f85c2f174. NOT RUN.
# Each was applied to an in-memory copy of the roster at 5d6f3f166d (op functions of
# roster_edit.py) and accepted. Carry numbers are 0-based and hold for that roster only:
# if the roster has moved, re-read them first. No carry is dropped, so numbers do not shift.
# Usage, from a fresh checkout of origin/main: WT=<empty dir> bash edits.sh
set -euo pipefail
: "${WT:?an empty directory for the edit worktree}"
re() { python3 tools/audit/seat/roster_edit.py "$@" --worktree "$WT" --lint-cwd "$PWD" --push; }

# --- groups that can close now: every carry marked first, then the stage ---
re set-stage R12-GOV-selftest-refusals done --at-sha 76bdc70197
re mark-carry R12-OWNER-INSTALL-REPLAY 0 implemented 627b671c1a
re set-stage R12-OWNER-INSTALL-REPLAY done --at-sha 627b671c1a
re mark-carry R12-ONE-ENGINE-P1 0 implemented 1ddb1da33f
re set-stage R12-ONE-ENGINE-P1 done --at-sha 1ddb1da33f
re set-stage R12-ONE-ENGINE-P3 done --at-sha 01808f99c1
re mark-carry R12-NZONE-SOLVER 2 dismissed "standing text rule, no work of its own; the findings stay with their text groups"
re mark-carry R12-NZONE-SOLVER 3 implemented 9021428bab
re set-stage R12-NZONE-SOLVER done --at-sha 9021428bab
re set-stage R13-PREP-PER-ROOM-DESIGNS done --at-sha 9d5c348ffe

# --- single carries done on main; their groups stay open ---
re mark-carry R12-LEDGERED-SURVIVORS 0 implemented 84a7e7baab
re mark-carry R12-LEDGERED-SURVIVORS 1 implemented f4eb135aaa
re mark-carry R12-LEDGERED-SURVIVORS 2 implemented 24e881b964
re mark-carry R12-LEDGERED-SURVIVORS 9 implemented 24e881b964
re mark-carry R12-LEDGERED-SURVIVORS 10 implemented 8ce61c0af3
re mark-carry R12-LEDGERED-SURVIVORS 11 implemented 84a7e7baab
re mark-carry R12-LEDGERED-SURVIVORS 12 implemented 84a7e7baab
re mark-carry R12-LEDGERED-SURVIVORS 13 implemented 8ce61c0af3
re mark-carry R12-LEDGERED-SURVIVORS 14 dismissed "a seat instruction, spent: part 3 landed in #4958"
re mark-carry R12-SEAM-solver-tank-credit 0 implemented e693d46722
re mark-carry R12-SEAM-solver-tank-credit 1 implemented 386216eff3
re mark-carry R12-SEAM-solver-tank-credit 3 implemented b42056ea7e
re mark-carry R12-SEAM-actuation-feedback-P2 0 implemented 5b48fd6a6b
re mark-carry R12-SEAM-actuation-feedback-P2 1 implemented 07530ed6f9
re mark-carry R12-SEAM-actuation-feedback-P2 4 implemented 1397b4ebcb
re mark-carry R12-SEAM-actuation-feedback-P2 5 implemented 1397b4ebcb
re mark-carry R12-SEAM-actuation-feedback-P2 6 implemented d03a88e86f
re mark-carry R12-SEAM-actuation-feedback-P2 8 implemented d03a88e86f
re mark-carry R12-SEAM-actuation-feedback-P2 11 implemented 0a62438dcd
re mark-carry R12-SEAM-actuation-feedback-P2 12 implemented 1397b4ebcb
re mark-carry R12-ONE-ENGINE 1 implemented 77fbf7443a
re mark-carry R12-OWNER-STATELESS-DOCS 1 implemented e5f88abab7
re mark-carry R12-OWNER-ROUND-PLAYBOOK 1 implemented 26b42ae50c
re mark-carry R12-OWNER-SETUP-TESTS 0 implemented 7ac9786796
re mark-carry R12-OWNER-SETUP-TESTS 3 implemented 7ac9786796
