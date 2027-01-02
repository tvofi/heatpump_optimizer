Fix done: 63f060c057ae4876c0fb13f4e01d024f8816dac4

Group R13-BETA-CHANNEL, branch handoff-wip/r13-beta-channel-2. Main merged at 4a56951fdb79 (merge 380e37ae22); main has since moved to 496db1b2b4, merge-tree clean, not merged again.

The verdict (merge 636bd5f6d8) does not carry: delta review owed, 636bd5f6d8..63f060c057 in
- README.md 355-358 (way back from a trial is the backup);
- tools/release/stamp.py trial_notes, lines 462-466;
- its two self-test rows, lines 1192-1193 and 1714.

Ordinary stamp: self-test passes on branch (349 ok) and main (298 ok); main's self-test functions on the branch's code pass 297 rows, the one red is the coverage row naming trial_run only. release.yml's three changed run steps behave the same for tag v12.0.1. One difference: a notes heading with a trailing blank is refused.

Ran: stamp and ref_privacy self-tests, doc_claims, entities (3533), closure no-copies, structure, prepr scoped (PREPR_SKIP_CODE and _CLOSURES), body lint, carry audit. structure and no-copies ran before the README-only follow-ups.
Not run: the scoped gate (tests/run.sh), closure derivation, stress, a real GitHub pre-release, a real HACS home.
HACS documentation gives no entity name and no menu path for its pre-release switch; the README's HACS path is not confirmed by it.
