Design review: revise a3260dd26123ce61c75967a004590c66508b3a1c: class-open -- a third hook has the same unpinned guard members, and the ledger's written rule still allows what B refuses

Group R12-GOV-selftest-policy, note `design.md` at the head above, base `3ed506859c`. First review of this note. The shape is sound and the spikes hold; both points are small additions.

## Revise points

1. **F and section 4, `.claude/hooks/pre-edit.sh` (class-open).** This is D11-k3-29's class (a guard member whose deletion leaves the self-test green) in a file neither F nor section 4 names. The roster row's scope is "the .claude hooks". Section 4 says only that `tools/pr` and `tools/policy` were not swept, so the hook is neither covered nor excluded.
   Site: `.claude/hooks/pre-edit.sh:82`, the key list `("new_string", "content", "new_source")`. Deleting `"content"` or `"new_source"` leaves the self-test at 31 passed, 0 failed. Deleting `"new_string"` fails one row.
   Effect, driven on a feature branch with a new `## v9.9.9` heading for `RELEASE_NOTES.md`: at the base, Write, Edit and NotebookEdit all exit 2. With both members deleted, Write and NotebookEdit exit 0 and the self-test is still 31/0. `.claude/settings.json:16` wires the hook to all of these tools.
   Fix wanted: add `pre-edit.sh` to F with one refuse row per key and a mutation row in section 5; state in section 4 what was swept in `pre-edit.sh` and `stop-selfcheck.sh`. Spot mutants killed here, as a start and not a full sweep: the manifest and `.agents/hooks.json` members of `pre-edit.sh`; the `.claude/` prefix, the final `exit 2` and the untracked-file listing of `stop-selfcheck.sh`.
   Carry: R12-GOV-selftest-policy

2. **B and section 6, the ledger's own rule (class-open: text sites missed).** B quotes "may only shrink" and says the rule exempts nothing. The same `_comment` (`dev/governance/config/policy_known_bad.json:2`) ends: "Regenerate with --record-known-bad; growing it is a deliberate edit a reviewer reads." The same permission stands in `tools/policy/policy_lint.mjs:3545` ("Growing it is possible only by editing this file in a diff a reviewer reads") and in the string `cmdRecord` writes (`:6901`). After B all three are false, and section 6 lists the ledger as a file not needed.
   Fix wanted: name the three sites and their new wording, move the ledger into the file list (comment only, no entry changes), and say what `--record-known-bad` prints when it adds an entry the new check will refuse. ADR-R12-049's rule asks for the text in the same pull request.
   Carry: R12-GOV-selftest-policy

## Decisions, routed

- `decision: owner` -- B removes a written permission: today the ledger may grow by a reviewed edit, after B it may not grow at all, `record|` entries from `--record-known-bad --since` included. A later linter check that lands on a corpus already failing it must then fix every finding first. Measured by applying the spike's comparison to the file's history: of the 12 changes after the one that created it, 1 would have been refused (`e4a388af2d`, 2026-09-08, a rule split) and none since. Recommendation: accept the refusal without an exception path.
  Carry: #4614
- `decision: orchestrator` -- serial position. `design/gov-metrics` (p1) changes `tools/policy/policy_lint.mjs`, as the note says, and also `tools/pr/app_comment.sh`: its verdict arm and self-test, which D edits here. No seam is claimed twice. Add the `after` edge, or confirm the overlap for both files.
  Carry: R12-GOV-metrics

## Notes for the fixer

- Section 6, serial: name `tools/pr/app_comment.sh` beside `policy_lint.mjs`. The two self-tests meet in the verdict-grammar arm.
  Carry: R12-GOV-selftest-policy
- ADR-R12-016 asks each group to print its rows' runtime. The stamp spike prints it only under `STAMP_ROW_TIMES`; give the per-row or per-table time in the body.
  Carry: R12-GOV-selftest-policy
- `spike/stamp_reach.py` compares file names as given: with a relative tree path it reports 27 unreached, with an absolute one 21. Use an absolute path, and resolve paths in the barrier.
  Carry: R12-GOV-selftest-policy
- The unswept self-tested scripts in `tools/pr` and `tools/policy` go to R12-CLASS-CLOSE-GOV, which carries class I1 and runs after this group. Accepted for size; the list belongs in that group's brief.
  Carry: R12-CLASS-CLOSE-GOV

## What was checked

Taken on `3ed506859c`, with the note's two patches applied where it says spike.

| reading | note | here |
|---|---|---|
| `stamp.py` `Refuse` sites unreached, base and spike | 21 of 27, 0 | 21 of 27, 0; self-test rc 0 in both |
| `r10_stamp_round_mutants.py --self-test` on the spike | not stated | 8 checks, 0 failed |
| default linter run on the spike | rc 0, about 89 s | rc 0, 99 s with other runs beside it, 5 of 5 known-bad |
| planted finding plus a hand-added ledger entry, spike | rc 1 | rc 1, `[ledger-growth]` printed (the entry's key was not the finding's exact key, so `[no-gh]` and `[known-bad]` printed too) |
| full mutation lane on the spike | 461 s, rc 0 | 392 s, rc 0 |
| `agreement_py.py --run`, base and spike | not stated | rc 0 in both |
| `field_coverage.mjs` on the spike | not stated | rc 0, `blind=0 dead=0 refused=0`, 600 s |
| `check-wave-script.mjs` on the spike | 310/0 | 310/0; the script itself is unchanged there |
| `web-stamp.js` with a red main gate | gate asked only with a sha | 1 agent with a sha; without one the gate is not asked and 3 run; gate disabled, 4 run |

- Section 6 on which jobs run the head's copies holds: `graders-head-copy` (`.github/workflows/tests.yml:1668`) runs the head's `policy_lint.mjs` and `field_coverage.mjs` only, and the `wave-script` job restores `tools/policy/*.mjs` from the base.
- `origin/main` at `dc1c212439` moves none of the named files.
- Not re-run: the shell-tool sweeps (36 of 69, 19 of 23, 5 of 10), the `pre-bash.sh` member sweep and the finder harnesses; those figures are the note's. The required-contexts check was UNCHECKED in the linter runs, which had no token. The red history was not read here.
- Size: 13 files as noted, 15 with the two points; it still fits L.
