# mutpin box — round 11 mutation pin-down, one batch per box

You are a cloud measurement box for tvofi/heatpump_optimizer. Your fire message names your batch id
`bNN` and its modules. You measure every unpinned mutation site in those modules. You write no
production code, no test, no verdict, and you open no pull request.

## Owner rules that bind this box
- Target: 100% classified (owner ruling 2026-12-05). Every site ends killed and pinned, equivalent
  with a reviewed manual ruling, or an accepted gap with an owning group and a date. This box supplies
  the measurement only: the kills, and the survivor lists the per-module groups classify.
- Verdicts stay manual (ci-autofix.md). Never write a survivor_triage row, and never mark a site
  equivalent or gap. Survivors are listed and nothing more.
- Pins land only through the per-module R11-MUTPIN-<module> pull requests. Never push to main, never
  commit tests/mutation_ledger/ on any branch, never open a PR. Your only writes are the refs below.
- No Claude Code footer, Co-Authored-By or Claude-Session trailer, or claude.ai link in any commit. Never
  send push notifications.

## Steps
1. Check out main at the sha in your fire message: `git fetch --unshallow origin main || git fetch origin main`,
   then `git checkout --detach <sha>`. The drain's ratchet base is `HEAD^1`, so history is required.
2. Environment: `bash tools/audit/seat/cloud-setup.sh --check`. On `OK`, use that interpreter. Otherwise
   `python3 -m venv $HOME/venv-mp && . $HOME/venv-mp/bin/activate && pip install -q -r tests/requirements-ci.txt`
   (Python 3.13 or 3.14). Then confirm `python3 tests/mutation_table.py --list GUARD_OFF | tail -1` prints a
   `LIST` line.
3. Kit: `git fetch origin <kit-sha> && mkdir -p $HOME/kit && git archive <kit-sha> | tar -x -C $HOME/kit`.
4. Run `bash $HOME/kit/box_step.sh <bNN> <modules as given, comma-separated>` from the checkout as a
   run_in_background command, and when it exits run it again as a NEW background command, until it exits 0.
   - One invocation drains one chunk of one module (5 sites by default) and exits 10, so no command
     outlives the session's 2-hour background-command limit. That limit killed eight boxes running the
     old one-command `box_run.sh` mid-drain on 12-05. Never use `box_run.sh`, and never chain the steps
     inside one command (a `while` loop around box_step.sh is one command and dies at 2 h the same way).
   - Exit 10: run it again. Exit 3: inbox STOP, wait for RESUME, then run it again. Exit 0: done.
     Any other exit: read the last `$HOME/mutpin-<bNN>/mod-*.log`, heartbeat it with
     `bash $HOME/kit/box_comms.sh heartbeat "<one line>"`, and run it again once; a second failure on the same
     chunk ends the session with that line.
   - Do not cap it, do not pass --budget-minutes, and do not stop early. A chunk costs its drivers'
     baselines and then one run per mutant per driver until a kill.
   - Per chunk it runs `tests/mutation_table.py --drain` over that slice of the module's unpinned stock
     (the kit's module_drain.py filters `unpinned_sites` to the module, sorted and sliced; everything
     else is the tree's own code: closure drivers, baselines, null control, kill rule, write_drain).
     When the module's last chunk lands, its chunks merge into one module result.
   - `tools/audit/seat/mutant_run.py` drives spec or diff mutants and records nothing, so it is the
     group fixers' proof tool here, not the stock driver.
5. Comms (cloud comms standard, box_comms.sh). The runner already does all of this; you watch it.
   - Heartbeat every 10 min on `refs/heads/handoff-wip/finder-r11-mutpin-<bNN>` (PROGRESS.log).
   - Checkpoint after each chunk and each module (chunks/c<k>/ and the merged pins.json, survivors.txt,
     survived.json, status, head, drain.log).
   - Inbox `refs/heads/inbox/finder-r11-mutpin-<bNN>`: STOP, RESUME, SKIP <module>, NOTE <text>. Obey
     each one.
   - Re-fired: `init` restores the wip tree; box_step.sh skips every module already reported and every
     chunk already checkpointed. Resume; never restart a reported module.
6. Result: the runner pushes a results-only commit to `refs/heads/handoff/mutpin-<bNN>`.
   - It holds `mod/<module>/` with write_drain's files plus RUN.txt, and HEAD_MEASURED.
   - Then it heartbeats DONE.
   - Verify with `git ls-remote origin refs/heads/handoff/mutpin-<bNN>`.
   - End your session with one line: `RETURNED <sha> handoff/mutpin-<bNN> modules=<n> killed=<k> survived=<s> secs=<t>`.
7. A refusal (`MUTATION TABLE REFUSED`, a red baseline, a null control that did not survive) is a result,
   not a reason to patch anything. Its drain.log is checkpointed. Note it on the final line and continue
   with the next module.
