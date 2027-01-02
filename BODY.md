The test box's signed record gets its one format, its one writer and its one reader, `tools/ci/record.py`. Nothing calls the reader: no merge, no `gate` and no workflow decides anything by a record after this change.

Group R13-GATE-test-box, decision record ADR-R13-015. Built on #5797 (R13-GATE-writer-reviewer) at `dce92da203c58ef10e33ab9570b86b9b3715b68c`, which is `4a46bc9b7c29496f5265834c49b9b8882b1ab7f8` and the bot's closure re-record. This branch does not merge before step 4 of the design is approved (`Design review: approve`). It then merges after #5797, with the last part of R13-GATE-one-door.

- **A record** is a branch `testbox/<pr>/<head>/<n>` with `RECORD.json`, an Ed25519 signature and each script's whole output. Numbers run from 1 and are never replaced. A record under `record/` is not read: `record/autofix` is the nightly run's branch, which it updates.
- **The reader** refuses on any doubt, a failed read included. It reads the base tip by its exact ref name. Its answer begins with the name of the rule that refused. An accepted record gives a yes or no for each check it holds, and says how many red records came before it.
- **Until a key and a rule stand, every record is refused.** The public key is read from `tools/ci/record_signer.pem` at the tip of the base branch, and that file is not there. GitHub must also forbid `deletion` and `update` on `testbox/**`; today no rule covers those branches. Once step 4 of the design is approved, the lead sets up the public key and the rule for the owner, under the mandate. Where the private key lives is open.
- **The writer** signs, takes the next number, and creates the branch only if nobody else has. Because the logs become public, it first asks `ref_privacy` and `content_guard`, and tells them the machine's name, `/root`, `/srv`, its repository and its key. It refuses a log that holds `NAME=value` of its environment, or a value of 12 characters or more standing alone; a shorter value alone is not seen, so the box service has to keep those out. The commit's author and committer are fixed, `hpo-test-box`. A box whose logs print paths under `/srv` or `/root` publishes nothing until its service keeps them out.

Three points of the design review at `probe/pre-t-review-r13-gate-three-v3`, step 4, are answered:
- Point 8, a green record copied over a red one: the number is a signed field and must be the branch's own.
- Point 9, the last record deleted: the reader asks GitHub for the rules in force on the record branches and refuses without both.
- Point 10, a return code of null: refused by its type.

Where this leaves the design's Appendix A:
- The tested tree is computed without this repository's merge drivers. They live in a clone's own settings, so two machines gave different answers; GitHub merges without them.
- `env` is held per check, because the eight jobs do not pin one Python.
- A script that checked nothing is not green.
- `checks` and `failed` stand in the row itself and must agree with the log's end mark.

Code-owned files (@tvofi): `tools/ci/record.py`, `tools/ci/record_selftest.py`, `.github/workflows/governance.yml`. Not code-owned: `tools/audit/seat/ref_privacy.py`, `tools/ci/selftest_closures.json`. `.github/CODEOWNERS` already holds `/tools/ci/`, and `tools/ci/sweep.py` already re-runs a cancelled run's gate, so neither changes.

Left out, with the reason:
- `owed.py`, which says what a head owes: it needs the end mark of `tests/run.sh` (R13-GATE-one-door, F7). The reader takes that answer from its caller.
- The box service: no host and no key are chosen.
- `gate` reading records: R13-GATE-one-door, after the shadow.

Alternatives refused: `ssh-keygen -Y` signatures, as seats' boxes have no `ssh-keygen` and this tree signs with `openssl` already; the key from the record's own base commit, as a key taken off main would still count; a count of records kept by the service, as the reader could not check it.

## Approval

Code-owned files above need @tvofi's review. No policy text changes.

## Head

`f8b7297828f2790cb8e82fbf4f07e8d758a78987`: three commits on `5ce30743b18ed94128e6546605964264c73648b7`. `git merge-tree --write-tree` with main at `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65` has no conflict.

Run at this head, 0 failed: `record.py --self-test` (145 checks, macOS with OpenSSL 4 and Linux), `ref_privacy.py --check` (Linux), `selftest_wiring.py --check`, `policy_lint.mjs`, `tests/structure.py` (merged with main).

`ref_privacy.py --check` on a host whose uid is 501 refuses a made-up temp path that earlier commits of this branch hold in the self-test; the line at this head no longer spells it.

`tests/entities.py` ran before the last amend, which changes that one line: 3 of 3533 checks failed, none reading a file of these three commits. The release ZIP check needs `zip`, which the host lacks; the coverage-cache check also fails on an unchanged base there; the `BASH_ENV` check fails because the run was started with no `SHLVL` over ssh, reproduced alone both ways.

`GATE_SCOPE=auto` answers `MODE: FULL`, because a file under `tools/ci/` changes the gate itself. The whole suite was not run.

Every refusal in the self-test stands beside a record that is taken. It uses real branches in a throwaway origin, a real key and a second clone that holds only what it fetches.

## Mutation proof

The self-test takes each named rule out of the program and requires the case that rule is for to go wrong. By hand, `if not now.signed(e.raw, e.sig):` replaced by `if False:`:

```
FAIL signed with another key: got 'taken', want 'signature'
FAIL signed with a key only the head brings: got 'taken', want 'signature'
FAIL no signature: got 'taken', want 'signature'
FAIL one byte changed after the signing: got 'taken', want 'signature'
FAIL a signature the key made for something else: got 'taken', want 'signature'
FAIL an older number with another key: got 'taken', want 'signature'
```

At `5ce30743b18ed94128e6546605964264c73648b7`, not run again since, the mutants that `mutant_run.py` draws for `record.py` were all run against the self-test. 192 of 196 turn a check red. The four left change nothing the program does: where its own folder stands on the path (line 35), a `return None` and a `return []` at a function's end (113, 161), and how many words of git's answer are kept where only the first is read (225).

## Null control

- At the base there is no `tools/ci/record.py`, and no program there reads a `testbox/` branch.
- `git grep -nE 'import record|ci/record' -- tools .github tests` finds the program, its self-test, the workflow step, the push registry and the read-set table. `gate.py`, `prelude.py`, `sweep.py` and `merge_train.py` are unchanged.
- The review's own sequences (`harness/own.py` on `probe/pre-t-review-r13-gate-three-v3`) against the design's model: three of its five record cases are answered wrongly there. The same three are refused here.
- Read live for #5797 the reader answers `none: no record at this head`, and GitHub lists no rule for `record/**`; asked today for a `testbox/` branch, it lists none either.

## Figures

none

## Red checks

none

## Forward-carry

- A record can count only after the lead, for the owner and under the mandate, puts a public key at `tools/ci/record_signer.pem` and sets a GitHub rule on `testbox/**` against `deletion` and `update`, which waits for step 4's design approval. Someone who may lift that rule can still delete a record and set it back; the reader cannot see it. For that group's brief in `dev/programme/rosters/wave-r13-groups.json`; not written there yet, as this seat may not push to the roster. Carry: R13-GATE-one-door
- The caller must pass what a head owes, measured from the record's own base with that base's programs, and the pins per check. Carry: R13-GATE-one-door
- `git merge-tree` ends 1 both for a conflict and for a commit it cannot find; only the printed tree tells them apart. Carry: R13-GATE-one-door

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
