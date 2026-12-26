Fix review: merge 8d8c15c19f45e12b1ed79b27c66f688f36b7712f
pending-ci: gate

Round 1. Reviewed: the diff against merge base fa4cebecc866c65898c444af7b823637e8886d04 (4 files) and the published BODY.md, whose head is this one.

## What was checked

RESULT rule text: unchanged. `.cursor/`, `.agents/`, `.claude/`, `AGENTS.md`, `CLAUDE.md` and `dev/governance/` have identical git trees at base and head.
RESULT null control: the Antigravity plugin, rendered at base and at head into the same path with only the head SHA normalised, is byte-identical in every generated file; only the sync-state hashes differ. No placeholder is left unfilled.
RESULT generators: `rules_sync.mjs --check` rc 0 at both ends; its self-test 17/17 at base, 21/21 at head; `agy_sync_from_claude.py --self-test` 17/17 at base, 19/19 at head.
RESULT drift, on the real tree, each reverted: a line appended to `.cursor/rules/claim-files.mdc`, that file removed, the platform file's index text changed, a canonical rule changed: each rc 1 with DRIFT; rc 0 after the revert.
RESULT mutants of the added lines, 10 and one control (green): 4 killed (platform file dropped from the source digest, header emptied, index intro dropped, index intro hard-coded), 6 survive; survivors in finding 1.
RESULT body table: agrees with the trees and the generators' code, except finding 3.
RESULT neighbours: policy_lint 0 errors, structure ratchet passed, layout ok, the new file is INERT and there are no orphan files, the architecture vector is identical at both ends, `git merge-tree` with main is clean. VERSION, the manifest, the notes, `tests/` and the claim files are untouched.
RESULT combination matrix (D12): no row is reached. The diff touches no file under `custom_components/`, no plan input and no plant model.
RESULT simplicity: no threshold, gate or special case is added; one file and one small section reader per generator. The body's reason for two readers (Node on the tree, Python on a git ref) holds.

Not run here: `tests/entities.py` (no Home Assistant in this box; it stops at the import at base and head alike), the full gate, `env_drift.py --all` (its baseline checkout failed here; the diff moves no fixture or production file). The red history was not read.

## Findings, none blocking

1. Note: unpinned: six mutants of added lines survive the self-tests: placeholder filling removed from `platform_section`; the `orchestrator` section swapped for `header`; the `header-minimal` text emptied; the refusal on a missing section removed (one mutant per generator); the refusal on an unreadable platform file removed. The orchestrator and minimal-header texts were equally unpinned at base (re-run there: 17/17). Placeholder filling and the two refusals are new. The named mutation proof is not vacuous and the rendered output is correct today, so this does not block. One check that a rendered plugin has no unfilled placeholder and carries the runbook heading, and one that removes a section, would kill all but the minimal-header one. The body has no `## Unpinned sites` answer for them.
Carry: R11-CARRY-MACHINERY-CHECK

2. Note: self-test scope: `selftest_scope.py precheck` at this head says UNDER-SCOPED, step `agy-local-ports` misses `tools/policy/platform_antigravity.md` (and six other reads it lists, not traced to this diff). Until the table has it, an edit of only that file does not run the agy self-test on a pull request (`select --change M:` that path picks 26 steps, not this one). Main's drift step treats this as `ABSORB OWED`, a note, and the standing absorb adds it, so no red is expected.
Carry: R11-SELFTEST-SCOPE-P3

3. Note: overclaim: the platform file calls itself the only place Antigravity details are written, and the body says all the hand-written text moved. One sentence stays in code: `render_policy_rules_skill` in `agy_sync_from_claude.py` still writes "in Antigravity, read the applicable reference file(s) below before acting on their paths". The body's row for `hpo-policy-rules` does not list it. It is platform text, not rule text, and is unchanged.
Carry: dismissed: wording only, and the generated output is unchanged and correct

4. Note: for tvofi: the body rightly lists sentences in the runbook and header that are phrased as rules but stand in no canonical file. They are byte-identical to before, so this change neither adds nor alters a rule; whether any should bind every seat stays open.
Carry: dismissed: existing text, already put to the owner in the body
