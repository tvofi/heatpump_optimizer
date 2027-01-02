Fix review: merge 63f060c057ae4876c0fb13f4e01d024f8816dac4
bus-nonce: none was issued with this job
Seat: 7e634393f339

Scope: the delta 636bd5f6d8..63f060c057. Main's merge 380e37ae22 needed no hand resolution (empty `--remerge-diff`); the branch's own diff moved only in README.md and the way-back block of `stamp.py` with its two rows. `merge-tree` with main c28f5f7ed9 is clean.

Blocking findings: none.

README steps, read against the live pages:
- Marketplace page: confirms the path Settings > Devices & services > Marketplace, the repository's device page, the Pre-release entity disabled at first, and "Do not use this option to return to an earlier version after an update. Restore a backup instead."
- HACS pages: confirm only that the switch exists, is disabled at first and can be enabled. They give no entity name, device or path. HACS's own source does: `switch.py` and `translations/en.json` name it "Pre-release", `entity.py` puts it on a device named after the repository.
- Going back: Home Assistant's backup page says the parts chosen are overwritten, and the settings part holds the config folder. So the home gets the old code and settings back and loses what it set, learned or recorded since.

Ordinary stamp, `stamp.py` and `release.yml` of main, 636bd5f6d8 and this head, each on a local copy of main c28f5f7ed9, v12.0.0's notes body with this window's numbers, dry and real (no push; --allow-red --allow-rowless --no-flush):
- clean heading, CRLF notes, a blank on the older heading, a missing number: same exit, output and committed tree at all three.
- `## v12.0.1` with a trailing blank or tab: main stamps it; 636bd5f6d8 and this head refuse under rule 4 before writing. That is the whole difference found.
- After a trial was cut in the same clone, the ordinary stamp wrote the same tree.

Trial on that copy, pushed to a local origin: stopped before the push leaves no tag; stopped between push and local tag, the re-run sees beta.1 as taken and refuses ("nothing was merged since"). main did not move. The tag passes release.yml's tag, on-main and tree steps. tests_gate was stubbed green.

Mutants, mine, one at a time, `stamp.py --self-test` (control passes): 11 of 12 fail a named row: wrong stable version, instruction removed, `update.install` back, block misplaced, backup sentence removed, heading stripped, late check strict, origin's tags ignored, bound off by one, numstat refusal off, not a pre-release. Survivor: first note.

Suites at this head: stamp self-test passes (349 ok, and 349 at 636bd5f6d8); doc_claims 493 passed; entities 3533 passed; ref_privacy self-test passes.
Not run: the scoped gate, a real GitHub pre-release, a real HACS or Marketplace home. Check runs were not read: there is no pull request.

Note: test-gap: no row fails when "Restoring also undoes every other change" is deleted from the trial notes. Carry: dismissed: one advisory sentence; the instruction itself is pinned
Note: docs: README step 2's "(HACS before 2026.11)" path and step 3's name are not in the HACS documentation. Your brief says such text must not claim them; I did not block, because HACS's source confirms name and device, the steps are unchanged since the last verdict, and the contract blocks on a false sentence. If you hold the stricter rule, this is the one line to change. Carry: dismissed: true by the HACS source
Note: docs: "every other change made in Home Assistant" does not say that sensor history and learning since the backup go too. Carry: dismissed: incomplete but not false
Docs: a trial is undone by restoring the backup, the switch installs nothing, a notes heading must match exactly | going back, older version, downgrade, pre-release, trial version, beta | none
