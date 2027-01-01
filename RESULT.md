Fix review: request_changes f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf
Seat: 21d2305d4f64

Group R13-GATE-writer-reviewer, step 1b, first pull request. First review round of this code. Base main 8eef4ff1b8. Body head equals the measured head.

**In short.** The naming and the comparison work, and no seat got another seat's name by accident. Two things block: a self-test that CI runs is red on the branch and green on main, and five tools now stop their old work when `seats.py` cannot answer, while the body says nothing refuses. Both repairs are small.

## Findings that block

**B1. `remerge_main_selftest.py` is red on this branch.** 7 of its 11 checks fail at the head; on main 0 fail. Seen twice at each end.
- Cause: the self-test copies `pr_args.sh` into a throwaway repository without `tools/ci/seats.py`. `remerge_main.sh` line 31 then stops at `REMERGE FAILED 1 at name`. With `HPO_SEATS_PY` set to the real file the same run gives 0 failed.
- CI runs it: `governance.yml`, step `seat-controls`, whose recorded closure holds `pr_args.sh` and `remerge_main.sh`, so this diff selects it. The pull request would be red.
- The body's list of self-tests does not name this one. `pr_args.sh` and `handoff_push.sh` got the variable; this file was not changed.
- Repair: set `HPO_SEATS_PY` in the fixture, or copy `seats.py` and `ghapi.py` into it.
- Again: `python3 -I tools/audit/seat/remerge_main_selftest.py`
Carry: R13-GATE-writer-reviewer

**B2. The tools stop when `seats.py` is absent, fails or hangs.** Each was run on main and on three copies of the head: file removed, file that exits 3, file that sleeps.

| caller | main | absent | fails | slow (cut off after 12 s) |
|---|---|---|---|---|
| `hpo_exec.sh 'echo ran'` | rc 0, runs | rc 2, runs nothing | rc 2, runs nothing | hangs |
| `delivery_row.sh` `commit_row` | rc 0 | rc 1, no commit | rc 1, no commit | hangs |
| `pr_args.sh` `merge_main_with_drivers` | rc 0 | rc 1, no merge | rc 1, no merge | hangs |
| `session-start.sh` | rc 0 | rc 0, no name | rc 0, no name | hangs |

- By reading, not run: `handoff_push.sh` line 215 (`exit 1`), `remerge_main.sh` line 31 (`exit 1`), and `update_pr.sh` and `open_pr.sh`, which use the two functions above.
- `hpo_exec.sh` is the widest: an `HPO_SEAT_ID` that is no id makes every command of an Antigravity seat fail, also those that commit nothing.
- The hook's header says it never blocks. Nothing limits how long it waits for `seats.py`.
- The self-tests pin the stop (`no name, no commit`; `a seats.py that cannot run stops the merge`; `refuses an HPO_SEAT_ID that is no id, running nothing`). The design asks `seats.py` to refuse a wrong id; it does not ask the tools to stop.
- Repair: on a failure or after a few seconds, use plain `tvofi` and say so on stderr. The commit then reads `missing`, which is what the count is for. Turn those three checks round. `update_pr.sh`'s name check must use the same fallback. If stopping is wanted, the body must say so and it belongs in the second pull request.
Carry: R13-GATE-writer-reviewer

## Notes, none of which blocks

**N1. `report --since <its merge>` in `standing-merge.md` invites a commit sha, and a sha is not refused.** `git log --since=<sha>` gave all 2681 merges on main, each with its own API read; I stopped such a run after 1303. `--since nonsense` prints `merges=0` with rc 0. Write "the time of its merge", and have `report` refuse what is no date.
Carry: R13-GATE-writer-reviewer

**N2. `attempt` does not catch every failed read.** A `JSONDecodeError` or a `KeyError` raised in a read leaves `attempt`, so one bad answer would still end the whole `report` without its last line. HTTP errors, lost connections and timeouts are caught. This is what is left of design note 4. Tried on `attempt` itself, not with a real bad answer.
Carry: R13-GATE-writer-reviewer

**N3. `env -u CLAUDE_CODE_SESSION_ID` leaves `CLAUDE_CODE_REMOTE_SESSION_ID`.** An Antigravity seat started inside a cloud seat's box, with the command its brief gives, gets the cloud seat's hash and its own `HPO_SEAT_ID` is ignored. The error is on the safe side (`same`). Clear both in `agy_dispatch_brief.py` and `platform_antigravity.md`.
Carry: R13-GATE-writer-reviewer

**N4. Design note 1 has a control in one of its two places.** Naming the second copy of `hpo_exec.sh` again in `agy_dispatch_brief.py` turns its self-test red. In `platform_antigravity.md` the self-tests of `seats.py` and `agy_dispatch_brief.py` and `rules_sync.mjs --check` stay green.
Carry: R13-GATE-writer-reviewer

**N5. `HANDOVER.md` no longer says what to do when the hook set no name.** The old text told a seat to set the four variables itself. Without python3, or with a wrong `HPO_SEAT_ID`, the hook writes no name and prints nothing about it.
Carry: R13-GATE-writer-reviewer

**N6. `name` takes any base.** An empty base gives a name that starts with a space, and a line break stays in the name. Every caller passes `tvofi` or `hpo-fixer`, so nothing reaches this today.
Carry: dismissed: no caller passes such a base

## 1. The design's notes

Each part was taken out in a clone of the head and the self-test run.

| note | built | control when removed |
|---|---|---|
| 1, second copy of `hpo_exec.sh` | yes, both places | red in one, green in the other (N4) |
| 2, older only when neither name has a hash | yes | red: `report, pull request 2` |
| 3, a verdict without `Seat:` is `missing` | yes | red: `a verdict without a seat line` and more |
| 4, second try, then `unread` | yes, but N2 | red: the self-test ends in an error |
| 6, spellings, and the exception tied to lines | yes | red for both: the spellings, and a new bare line in `cloud_dispatch.py` |
| 7, the hook's self-test | yes, 42 passed | not needed as first thought: the name's function stands outside `env_lines`. Name left out of `--env-lines`: red. Address condition removed: red |
| 8, `G` in `update_pr.sh` | deleted | red when put back |
| 9, `HPO_SEAT_ID` must be an id | yes | red: three texts |

Carry lines: the group is in the round 13 roster as `not-started`, so it is live. Its `carry` list there is empty, so nothing has been delivered yet; the merge has to do that.
- Note 5: true for what was read. `cloud_relay.sh`, `merge_train.py`, `train.sh` and `tick_loop.sh` clear no session id on the way to the two tools. `tick_loop.sh` uses `env -i` only for its self-test.
- Note 10: true, it is open for the owner.
- The two local-machine checks: true, they cannot be seen from a box.

## 2. Names

| tried | answer |
|---|---|
| this box, `me` | `21d2305d4f64`, the same as `seat=` in this job's claim commit |
| no id, or only `cse_` | `me`: rc 1 and the instruction; `name`: the plain base |
| another session's hash already in the name | replaced; removed when there is no id |
| `HPO_SEAT_ID` that is no id | `me` and `name`: rc 1 |
| two seats given one id | one hash, as must be; two `HPO_SEAT_ID` with the same first 8 characters too |
| a seat started in another's box | a cloud box: the outer seat's hash, since the remote id is inherited and wins |
| an id or a base with shell or git-ref characters | the id is only hashed; the base is printed as it is; nothing is run |
| `ask abc` / `ask 0` / `ask 99999999` | usage error rc 2 / `unread` / `unread`, both rc 0 |
| `ask 5054 5051` | `pass`, `missing`, as the body says |

Can one claim a name it did not get? Yes, by setting the id by hand. The program and the body both say it catches a mistake, not a lie. By accident I found only the inherited id, which errs towards `same`.

## 3. Does anything refuse?

Yes, see B2. No gate, merge or verdict program calls `ask` or `report`. The programs that read a commit's author use the address, the GitHub login or a bot's name; the one that compares a seat's name is `update_pr.sh` line 184, and it follows the new name. `bus.sh` and `merge_train.py` neither refuse nor remove a `Seat:` line.

## 4. The hook

| where | result |
|---|---|
| local, a contributor's address | 7 lines, no name written |
| local, the seats' address | keeps `tvofi`; any other name becomes `hpo-fixer`; hash added |
| cloud box | `hpo-fixer` and the hash |
| no python3 | rc 0, 7 lines, no name; `--env-lines` rc 0, no name |
| `seats.py` hangs | the hook hangs (B2) |

## 5. Policy text

No check was lost. One line of guidance was: N5. For approval under mandate 7995383668:
- `dev/governance/roles/fix-review.md`: the verdict carries `Seat: <hash>`, or none without an id, or `Seat: <hash> helper`; `Carried from <sha40>` when restated at a new head; a reviewer never merges main into the head.
- `dev/governance/roles/standing-merge.md`: `seats.py report` daily until #3394 ends it, and each line but `pass` is reported (wording: N1).
- `dev/programme/HANDOVER.md`: the hook sets name and address; the plain name is never set over it; the relay and the train start from a session's shell. The order to set the variables in every shell is gone (N5).
- `tools/policy/platform_antigravity.md`: wrap commands with `env -u CLAUDE_CODE_SESSION_ID HPO_SEAT_ID=<id8>`; the second copy of `hpo_exec.sh` is no longer offered (N3).
- `tools/audit/seat/agy_dispatch_brief.py`: the same for a dispatched seat, and never invent an id.
- `tools/audit/seat/cloud_dispatch.py`: a reviewer writes the `Seat:` line under the nonce.

## 6. `tests/typing_ruler.py`

Confirmed: 29 errors on the branch and on main in this box, with identical output (`config_flow.py` 13, `services.py` 10, `assistant_flow.py` 4, `repairs.py` 2). Main's own CI does not show it: the job `tests / typing` on 8eef4ff1b8 passed, with `errors did not grow`. Home Assistant 2026.12.4 and mypy 2.4.1 are the same in both places, so those versions are not the reason; I did not find it. The branch changes nothing under `custom_components/` or `tests/`, so the red is not its doing.

## What was run

- At the head, 0 failed: `seats.py` (183), `session-start.sh` (42), `handoff_push.sh` (13), `delivery_row.sh` (8), `hpo_exec.sh` (6), `pr_args.sh` (324), `agy_dispatch_brief.py` (10), `cloud_dispatch.py` (273), `update_pr.sh` (8), `app_push.sh` (261), `app_approve.sh` (367), `cloud_relay.sh` (601), `tick_loop.sh` (48), `cloud-setup.sh` (30), `train.sh`, `open_pr.sh` (5).
- At the head, red: `remerge_main_selftest.py` (B1).
- Pass: `tests/structure.py`, `policy_lint.mjs`, `policy_lint.mjs --budgets`, `brief_lint.mjs`.
- `tests/entities.py` did not start here: the python used has no `homeassistant`. Not a result either way.
- Not run: the gate, the mutation table, `mutant_run.py` over `seats.py` (so the 7 survivors the body names are not confirmed), `report` to its end on a real period, `handoff_push.sh`, `open_pr.sh` and `update_pr.sh` against GitHub, anything on a local machine. The red history was not read here.
- A fault of mine: one of my tests emptied this box's `/usr/bin/env` at 09:38. It was restored from the distribution's package with the recorded checksum, and every self-test then in progress was run again; the results above are from after that, or from before the fault.
- The scripts for B2, section 2 and section 4 were made by this reviewer and are not committed; the tables say what each did.
