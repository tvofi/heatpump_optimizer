Repair done: 4a46bc9b7c29496f5265834c49b9b8882b1ab7f8

- Code: refs/heads/handoff-wip/r13-gate-1b-4, one commit on ece06625818b6ac1cb14f3886a2c6616140e952d. origin/main not merged: no conflict.
- T1: session-start.sh writes the seat name line with the reviewer's read loop. Two new self-test checks (stderr appended to a file keeps its line; stderr closed leaves a copy of the hook whole), both red with the old `tee /dev/stderr` line (67 passed, 2 failed), green now.
- T1, same construction elsewhere: a search of tracked non-Markdown files found one more, governance.yml's record step (`tee /dev/stderr` into the step summary). The diff touches that file, so it has the same loop now. Not run in Actions. No other hit.
- T2: seat_name_fake has `empty` and `rubbish`, both in the hook self-test's loop; with the shape rule replaced by `elif true`, eight checks fail (61 passed, 8 failed).
- N7: `read -r -n 200` on the first line of seats.py's output. With a seats.py writing one endless line, seat_name gives the plain name after the time limit (8 s). No self-test case. The loop over seats.py's stderr, taken when rc is not 0, still reads whole lines.
- Green at the head: session-start.sh (69), seats.py (202), pr_args.sh (332), open_pr.sh, update_pr.sh, handoff_push.sh (16), delivery_row.sh (10), hpo_exec.sh (9), selftest_scope.py (188), policy_lint.mjs, selftest_wiring.py --check, bare_array.py, shell_hazard.py --check --all, tests/structure.py, policy_lint.mjs --pr-body on BODY.md (red history not read).
- Not run: the gate, prepr.sh --self-test, the other self-test steps of governance.yml.
- BODY.md and TITLE.txt are beside this file.
