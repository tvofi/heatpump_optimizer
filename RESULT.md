COMPLETE

Fix review: merge b1b9164b92287970e9893061f45876520b3d63c3
Fix review: blocked 0774e16136288660d8dc10700e953e296b31453e class-open: pins added or moved down that nothing requires (e.g. an old release of an unrelated project)

# review-r13-ha-deps-3 (third round)

**The decision.** PR 1 may be opened. PR 2 may not yet: F1 to F5, N1 to N3 and P4 are all gone, but one way in of the class F1 and F2 belong to is still open (G1). The repair is one condition. With `HA_TYPING_AUTOMERGE` unset, G1 cannot reach main without a person, because no approval is given. With it `on`, G1 can.

Main is `dfbf802919`. Only `bcf4edc21f..b1b9164b92` and `d1e272d047..0774e16136` were reviewed. G1 is older than that difference: it gives the same output at both ends, and the second review did not find it. It is raised here because it came out of attacking the F1 and F2 repairs, and because that review blocked on this class.

## Finding on PR 2

**G1 (blocks). A pin that nothing requires passes every condition.** `tools/ci/ha_typing_bump.py`: `verify_bundle` (`changed`), `verify_automerge` clause 6.
An added pin is checked for its hashes, age, yank and wheel, never for why it is there. Nor is a pin that moves down, unless the target names it with an exact version. Run on the real lock with live PyPI, the switch `on` and every clause read (`harness/live.py`):

| lock | verify-bundle | conditions refused |
|---|---|---|
| control: homeassistant 2026.12.3 to 2026.12.4 | rc 0 | none |
| the same, with `iniconfig==2.0.0` added; no pin in the lock names it | rc 0, cooldown met | **none** |
| the same, `acme` 5.12.1 down to 1.10.0 | rc 0, cooldown met | **none** |
| the same, `aiohappyeyeballs` 2.7.1 down to 2.1.0 | rc 0, cooldown met | **none** |

How it reaches main (read from the workflow, not run): `prepare` installs the new lock and starts that Python for mypy before any cooldown is read, and writes the bundle afterwards in the same step. A release published an hour ago can therefore run code there and replace the bundle. The replacement leaves that release out and adds an old release of the attacker's own project, with PyPI's true hashes. `publish` finds nothing wrong, so the 72 h cooldown is passed by. `mypy_rc` comes from the same job. The next run's `prepare` has to be taken over in the same way, since the lock at the head must equal the lock just checked.
Smallest repair, in `verify_bundle`, which already reads `requires_dist` of each changed pin:
- refuse an added pin that no changed pin's `requires_dist` names, and refuse when that list is unread;
- refuse a pin that moves down, unless the target requires that version;
- one test for each.

The first rule fits the real lock (`harness/repair_check.py`): of 117 pins, 111 are named by another pin. The other six are already in the lock, so they are not added pins. It has not been built or tried in the tool. It does not stop a taken-over job from adding a package that a changed pin does name, such as an optional one; those remain covered by the cooldown and the hashes.
Carry: r13-ha-deps

## 1. The findings of the second review

The finder's harnesses, unchanged, at `d1e272d047` and `0774e16136`. My output equals the fixer's committed output in all four files. My own cases are in `harness/mine.py`, run at both ends.

| finding | finder's harness, before and after | my own attack at the new head | gone |
|---|---|---|---|
| F1 | A2, A4: rc 0 to rc 1. A3: cooldown met to not met. Recompile with uv 0.14.0 and live PyPI: 1 hash stays 1 (161 in that review) | one digest too many, one too few, a file without a digest: refused. A file without a time, or a late yanked one: cooldown not met. PyPI unreachable: refused. Version respelled with another hash: refused | yes |
| F2 | A1: rc 0 to rc 1 | 15 forms: carriage returns, marker, direct URL, form feed, U+2028, an option in the header, sha512 beside sha256, a wildcard version, no last line end and others: all refused. Six of them passed every condition before | yes |
| F3 | S1, S2, S3: approval left, now none. S4 still merges | each of `land`'s 8 calls made to fail in turn, before and after it took effect. After any failed approval or merge, none stands. One stands only where the first read or the dismissal itself fails, and then rc 2. An approval that is review 101 is withdrawn | yes |
| F4 | 61 mutants, 0 survive, control passes | the rows are the finder's plus the fixer's 13; the dropped row, "approval any head", has no line left to change | yes |
| F5 | both files are in `INERT_EXCEPT` and in both closures of the joined tree | the full recording is the fixer's; I read its log and did not record again | yes |
| N1 | the permissions are passed at each mint, and a test compares them | without an approver token, `land` ends with rc 3 and writes nothing | yes, in the code; the live grant is step 7 below |
| N2 | the body says it (read) | none | yes |
| N3 | 409 gives a `::warning::` (S2) | a merge GitHub made but whose answer was lost: rc 1, "merge refused", though merged. It errs to the red side | yes |
| P4 | `tests/doc_claims.py` on main with PR 1: rc 0 | the split sentence says what the code does | yes |

## 2. "To know before the next review"

| point | ruling |
|---|---|
| A waiting pull request may be sent a reviewer | Accept. It costs a review at most. |
| The withdrawal takes a seat's approval too | Accept. The effect to know: a seat that approves and does not merge at once loses the approval at the next run, within 12 h. |
| An approval can outlive a killed run or a failed withdrawal | Accept. Both are seen: the run is red or cancelled, and `publish` cannot start until the next `withdraw` succeeds. |
| A late file makes the merge refused on every run | Accept, as it must be. The seat's action is to close the pull request: the next run finds the bot's own commit, writes the branch anew and opens another (read, not run). The cooldown then starts at the new file. |
| PyPI unread stops `publish` before the push | Accept. The next run is 12 h later, and the nightly's 72 h limit shows a lasting outage. |
| GitHub may need a moment after the approval | Open until step 9 below. If it happens, the 405 repeats on every run and nothing merges, so it is safe and visible as the warning. |

## 3. check_scopes at step 3f10

**It is main's, and it does not block.** The step runs only in a local `prepr.sh`; no CI job runs it on the tree. Units of dimension D5 over the cap of 4500, measured with `tools/audit/check_scopes.py`:

| tree | s9 | s10 |
|---|---|---|
| merge base `55c2b7f008` | 4545 | 4552 |
| PR 1 `b1b9164b92` | 4548 | 4552 |
| PR 2 `0774e16136` | 4560 | 4552 |
| main `dfbf802919` | 4688 | 4847 |
| main + PR 1 | 4691 | 4847 |
| main + PR 2 (holds PR 1) | 4703 | 4847 |

Main alone is over in eight seats. The merge makes s9 worse by 15 units, 3 of them PR 1's, and leaves every other seat as it is. The repair is a new cut of the seats in `scopes.json` for the whole of main, which belongs to the next round's preparation and not to this change.
Carry: dismissed: the overrun is main's own and needs a re-cut of the audit scopes

## 4. The dry run before HA_TYPING_AUTOMERGE goes on

Wait for the next stable release, with PR 1 and PR 2 merged, G1 repaired and the variable unset. Any other output stops the sequence.

| step | do | expected |
|---|---|---|
| 1 | Read the variable, and the approvals on any open `chore/ha-typing-bump` | not set; none by `hpo-approver[bot]` |
| 2 | Run the workflow on `main` with `dry_run: true` | `withdraw` green: `no approval of hpo-approver[bot] stands on any open pull request`. `prepare`: `status=ready`, `rc=0` from mypy. `publish` skipped. No branch, no pull request |
| 3 | Compare the bundle's lock with main's | only pins whose version changed differ; each added pin is named by a changed one; nothing moves down |
| 4 | Run with `dry_run: false` | `status=ok cooldown_ok=True new_sdist=0`, `ACTION=open-ready`, then exactly one `REFUSED:` line, `HA_TYPING_AUTOMERGE is 'off', not 'on'`. If a changed pin is younger than its limit, `cooldown_ok=False` and a second line for the cooldown: wait and go to step 5 |
| 5 | Read the pull request once `gate` has ended | author `hpo-author[bot]`, one commit, the lock alone, not a draft, no approval, no auto-merge; `gate` green with `tests / typing` run and not skipped |
| 6 | Run again | `ACTION=land`, `cooldown_ok=True`, the same single `REFUSED:` line, head unchanged, no approval |
| 7 | Read both Apps' grants and the token answers | author: contents and pull requests; in `withdraw`, pull requests alone. No approver token was minted in steps 2 to 6 |
| 8 | Have `hpo-approver` approve the head, then run with `dry_run: true` | `withdraw` names the pull request's number; the review reads `DISMISSED`. This tries the withdrawal against GitHub itself |
| 9 | Set the variable to exactly `on`, run, and watch | `ACTION=land`, `ready: every condition holds and gate is green at <head>`, `merged #<n> at <head>`, with that head as the merge's second parent. The approver's token holds pull requests alone. On `::warning ... HTTP 405`: no approval left; set the variable back and find the cause |
| 10 | Read main after the merge | its lock equals the bundle's, `gate` is green, the next scheduled run says `status=up-to-date` |

Steps 8 and 9 write to GitHub and need the owner's word at that time.

## 5. Joined with main `dfbf802919`

`git merge-tree` gives rc 0 for both; `tests/closures.json` is resolved by its ledger driver.

| check | main + PR 1 | main + PR 2 |
|---|---|---|
| `tests/entities.py` | rc 0, all 3498 checks pass | all 3520 checks pass (the exit code was not caught) |
| `tests/doc_claims.py` | rc 0 | rc 0 |
| `tests/typing_ruler.py` | rc 0 | rc 0 |
| `tests/structure.py` | rc 0 | rc 0 |

Neither difference touches `VERSION`, the notes, a claim file, a golden, a budget or `custom_components/`.

## Not run or not read

The workflow itself, the Apps' live grants, the environment's rules, the variable's value. The scoped gate, `prepr.sh`, `policy_lint.mjs`, the seat scripts' self-tests and the full closure recording were not repeated; the fixer's record of them was read. No red history was read. `mine.py`, `live.py` and `repair_check.py` are mine; the other harnesses are the second review's, and `mutate.py` is the fixer's copy of it with one path changed.
