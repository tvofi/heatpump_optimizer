Fix review: merge 951e33a9c2d844e74c91e8cc55e40be46c16e5f2
pending-ci: gate

Delta review of three commits on 739ec911fb80 (merge: `probe/pre-records-4898-rulings-739ec911-local`). They add 24 lines to `dev/programme/RULINGS.md`, six entries dated 2026-12-26, and remove or change nothing.

- The entries stand under the round 12 rulings, each with the group it goes to and the question it answers. Every quote is kept apart from the wording around it, so a reader can tell the ruling from the question.
- The quotes that also stand in the coordinator's notes of the day read the same there: the pre-filled answers, the simple checks, the known installs, the tools during the freeze, and the proposals. The question texts are the recorder's, and I cannot check them against the conversation.
- "six clarifications" is right: six are listed.
- Nothing private: no install, user or figure is named.
- The head merges with main 5b44b10d9568 without a conflict.

## Notes

- Note: two-timings: two older entries, still in the file, time accepted proposals otherwise than the new ones: 2026-11-13, "carried to the start of next round", and 2026-11-14, "Build timing: At round 11 start, per the freeze". The new entries have the tool groups built before the round ends. The later date governs, but a reader of the freeze section alone gets the old timing. Each of the two needs a pointer to the new entry, and `proposal-triage.md` the new timing.
  Carry: R12-CLASS-CLOSE-GOV
- Note: heading: the section is still titled "2026-12-23 to 2026-12-25" and now holds entries of the 26th.
  Carry: R12-OWNER-STATELESS-DOCS-P2-MOVES
- Note: group-rows: four groups the entries name have no row on the round 12 roster at 7277bfa6f4d9: R12-OWNER-INSTALL-REPLAY, R12-OWNER-RELEASE-SPEED, R12-OWNER-PROPOSAL-TRIAGE and R12-OWNER-PROPOSAL-BUILD.
  Carry: dismissed: a roster write, asked of the dispatch seat

## Run on this head

tests/md_tables.mjs passes.

## Not run

`brief_lint.mjs` was started and stopped unfinished, the machine being loaded; `policy_lint.mjs` was not started. Both passed at 739ec911 and are left to the gate here. tests/entities.py and the rest of the gate were not run. No body for this head was read.
