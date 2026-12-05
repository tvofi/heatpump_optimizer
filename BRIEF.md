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
4. Run `bash $HOME/kit/box_run.sh <bNN> <modules as given, comma-separated>` from the checkout, under
   Monitor or run_in_background. It is long: each module costs its drivers' baselines and then one run
   per mutant per driver until a kill. Do not cap it, do not pass --budget-minutes, and do not stop early.
   - Per module it runs `tests/mutation_table.py --drain` over that module's whole unpinned stock (the
     kit's module_drain.py filters `unpinned_sites` to the module; everything else is the tree's own
     code: closure drivers, baselines, null control, kill rule, write_drain).
   - `tools/audit/seat/mutant_run.py` drives spec or diff mutants and records nothing, so it is the
     group fixers' proof tool here, not the stock driver.
   - Time slice (kit 2026-12-06): the cloud session kills a background command at 7200 s, so the runner
     checkpoints every driver run and stops at 6600 s. It appends each (mutant, driver) verdict to
     `ckpt/<module>.jsonl` under the comms tree, pushed with the heartbeat every 5 min; a re-fire restores it
     and replays recorded runs (slice_ckpt.py). At 6600 s no new run starts, the partial result is dropped, the
     module stays unreported and PROGRESS reads `HB SLICE-END resume <module>`. Do not run anything by hand to
     finish it, and never raise MUTPIN_SLICE_SECS. A SLICE-END is not a failure and not a refusal.
   - Owned modules (kit 2026-12-06): `box_run.sh` does not run a module another box owns. A line
     `<batch> <module>` in the kit's skip.txt, or a module already reported (`mod/<module>/status`) on another
     box's `handoff/mutpin-*` ref, marks its seat `skipped` and moves on; the owner's result stands.
5. Comms (cloud comms standard, box_comms.sh). The runner already does all of this; you watch it.
   - Heartbeat every 10 min on `refs/heads/handoff-wip/finder-r11-mutpin-<bNN>` (PROGRESS.log).
   - Checkpoint after each module (its pins.json, survivors.txt, survived.json, status, head, drain.log).
   - Inbox `refs/heads/inbox/finder-r11-mutpin-<bNN>`: STOP, RESUME, SKIP <module>, NOTE <text>. Obey
     each one.
   - Re-fired: `init` restores the wip tree and the runner skips every module already reported.
     Resume; never restart a reported module.
6. Result: the runner pushes a results-only commit to `refs/heads/handoff/mutpin-<bNN>`.
   - It holds `mod/<module>/` with write_drain's files plus RUN.txt, and HEAD_MEASURED.
   - Then it heartbeats DONE.
   - Verify with `git ls-remote origin refs/heads/handoff/mutpin-<bNN>`.
   - After a SLICE-END the result ref holds only the modules reported so far; end with the line the runner
     printed, `SLICED <bNN>: ... re-fire resumes`, then the RETURNED line. The orchestrator re-fires you.
   - End your session with one line: `RETURNED <sha> handoff/mutpin-<bNN> modules=<n> killed=<k> survived=<s> secs=<t>`.
7. A refusal (`MUTATION TABLE REFUSED`, a red baseline, a null control that did not survive) is a result,
   not a reason to patch anything. Its drain.log is checkpointed. Note it on the final line and continue
   with the next module.
