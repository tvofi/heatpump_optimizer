Fix done: 00578b12712991cfc04ee4bc90a3c4bac638456f
# R13-BETA-CHANNEL

Branch handoff-wip/r13-beta-channel, base main 49896741. No release, tag or pull request was made.

- **Command:** `tools/release/stamp.py --trial --bump patch|minor --title T [--push] [--dry-run]` cuts v<next>-beta.N.
- **Where it lives:** the trial is a commit of its own, a child of main that main never gets; only the tag is pushed. VERSION on main and both claim files do not change, and `git describe` from main and every later stamp do not see it.
- **Why not on main:** VERSION on main is read by `version_tuple`, by the `claims-for:` check and by every window starting at the newest `v*` tag.
- **Refused:** a red main (`--allow-red` too), a round close, the eleventh in a round, a version below an earlier unshipped trial, nothing merged since the last trial, notes that leave out a merged pull request.
- **Round:** one major version, as decision 0016 makes it. The ten count over all its X.Y.Z.
- **Notes:** what is new since the previous trial is written by hand; the tool adds the way back to the last regular version.
- **release.yml:** publishes `-beta.N` with `--prerelease`, and refuses a trial whose parent is not on main or whose commit changes more than three version lines and the notes.
- **pages.yml:** a trial deploys no documentation, and a dispatch never picks one as the newest release.

## Measured
- Self-test rows before and after: on main's workflows 4 of the new checks fail; main's stamp.py has no `--trial`; at the head `stamp.py --self-test` passes.
- Real stamp on copies with local origins, `--bump minor --push`: main's stamp.py, the new one, and the new one beside two trial tags each give v12.1.0 with the same tree, 0a8e1c7a2051. The gate and the rows check were overridden alike in all three.
- Trial on a copy with a stubbed green gate: v12.1.0-beta.1 pushed; main and HEAD unmoved; `describe` v12.0.0; claim files unchanged; release.yml's on-main and tree steps, run on that tag, pass.
- 117 mutants of the new and moved stamp.py lines at 7dd08e49: 106 killed, 6 not parseable, 5 survived. Of the 5, two now have a killing check (shown by hand), one was a dead branch and is gone, two are equivalent here (`default=(1,0,0,0)`; `count=2` on a manifest with one version).

## Read in the sources (HACS 79c9f2a4, Home Assistant core f8e37d0b, AwesomeVersion 25.8.0)
- HACS and the Marketplace offer a pre-release only with the repository's Pre-release switch on; it is off, and its entity disabled, by default.
- They read the newest 30 releases and stop at the first regular one, so ten trials cannot hide it.
- AwesomeVersion: 12.0.0 < 12.1.0-beta.9 < 12.1.0-beta.10 < 12.1.0, so a trial home is offered the real release.
- Core's loader accepts manifest version 12.1.0-beta.1 as SemVer.
- Switching off offers no older version. `update.install` with `version:` does install one, in both; README.md and the notes say so.

## Gate at the head
- Every script the scoped gate names passes: class_ratchet, doc_claims, entities (3533 checks), harness_headers, md_tables, plan_view, card_drift. Also `closure.py selftest`.
- prepr.sh ran scoped, code and closure steps skipped as ordered: rc 0. Not run by it: the code-keyed steps and the recorded closures, which CI's closures-autofix repairs.
- At 11dcf6c6, one `--no-renames` flag in a self-test row earlier: agreement, brief_lint, policy_lint budgets, structure, layout, check_scopes (so no scopes.json edit was needed), and both copy runs above.

## Open
- Not tested: a real GitHub pre-release and a real HACS home. The first trial is that test.
- .github/ is code-owned, so the owner's review is needed.
- tools/audit/fold_ledger.py would date a row that starts with `vX.Y.Z-beta.N` by the regular tag vX.Y.Z; no such row exists.
