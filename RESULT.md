Fix review: request_changes 00578b12712991cfc04ee4bc90a3c4bac638456f mutation-vacuous: trial_run push guard, push key and non-force refspec survive deletion

# Review of R13-BETA-CHANNEL, base main 4989674191b5, round 1

The behaviour is right in every scenario run but the late-trial race (note 2). The block is three unpinned lines of `trial_run`'s push, the step that publishes a tag the `v*` ruleset keeps for good.

## Blocking
1. `tools/release/stamp.py` `trial_run`: three mutants pass the whole `--self-test`.
   - `push_always`: `if args.push:` made `if True:`. A run without `--push` would publish a trial.
   - `push_nokey`: `args.push_key, args.known_hosts` dropped from `push_via`. The trial would go to origin, which the tag ruleset refuses.
   - `push_force`: the refspec given a leading `+`. The deploy key bypasses the ruleset, so a published tag could be overwritten.
   Control: the first two planted in `publish_stamp` are killed (rows "push: main pushes the branch and the tag only through push_via" and "push: both pushes carry the key arguments").
   Two added rows kill all three and pass at the head: a trial with `dry_run=False`, no push and `push_via` a `1 / 0` double; and a keyed push whose `push_via` arguments must equal `(<commit>:refs/tags/<tag>, key, hosts)`.
   Carry: R13-BETA-CHANNEL

## Notes, not blocking
1. Note: a notes heading with a trailing blank ("## v12.1.0-beta.1 ") passes `notes_section`, which strips. `trial_notes` then finds no section and puts "Going back" at the end of the file (line 1431 of 1439), and the tag is pushed. By reading, release.yml's `grep -Fqx` then refuses the release: one of the ten is spent. A regular stamp uses the same strip.
   Carry: R13-BETA-CHANNEL
2. Note: a regular stamp landing between the trial's checks and its push is not noticed: both tags went out, v12.1.0 and then v12.1.0-beta.1. The Marketplace orders by `published_at`, so if the trial is published last, a home with the switch on is offered the trial and not v12.1.0 until the next release. `trial_run` takes no `stamp_hold`, and that hold stops the train, not another stamp.
   Carry: R13-BETA-CHANNEL
3. Note: a trial cut without `--push` leaves a local tag that counts. The same command with `--push` then asks for '## v12.1.0-beta.2'; deleting the local tag by hand clears it, and no message says so.
   Carry: R13-BETA-CHANNEL
4. Note: README.md and the generated "Going back" say what the trial learned "then starts again". By reading two cases are worse. A learning file saved by a newer store version is kept and never overwritten (`store.py` `keeps_document`), so learning is lost at every restart. A trial that raises `CONFIG_ENTRY_VERSION` does not load at all after going back (`async_migrate_entry` returns False). The backup step covers both.
   Carry: R13-BETA-CHANNEL
5. Note: `--allow-rowless` and `--no-flush` beside `--trial` are accepted and do nothing.
   Carry: dismissed: no effect on any output
6. Note: BODY.md is missing; the builder left none. It is owed before a pull request.
   Carry: R13-BETA-CHANNEL

Docs: README.md "To go back" and `trial_notes`: name the two cases of note 4.

## Measured (copies with local origins; gate and disposition check stubbed; no tag or release pushed to GitHub)
- Regular `--bump minor --push`: main's stamp.py, the new one, and the new one beside three trial tags each give v12.1.0. The tree without stamp.py and the notes is the same in all three (e4f5c8a65ab6).
- Red main: refused (rule 2); with `--allow-red`, a usage error. Nothing merged since the last trial: refused (self-test row).
- Ten trials over 12.1.0 and 12.2.0 pass; the eleventh is refused.
- A patch trial below an unshipped minor trial is refused; a regular v12.0.1 beside it stamps, and the next trial names v12.0.1 as the way back.
- After a trial main has not moved and `git describe` still reads v12.0.0.
- My mutants: 47 of the new and moved lines of stamp.py and release.yml, 35 killed. Beside the three above, nine survive: five equivalent behind the `fetch --tags`, rule 4 or the tag patterns (local_only_next, bump_local_only, body_empty_ok, trial_re0, tagnames_norefs), and four low-value (fetch_notags, filters, mode, rel_norenames).
- Self-test passes at the head; tests/entities.py passes, 3533 checks.

## What a home is offered (Home Assistant 2026.12.4 wheel from PyPI, read)
- The switch is named **Pre-release** and is disabled at first, under "Marketplace": README.md names it correctly. For HACS its documentation says the switches are disabled by default; it gives no entity name, and I did not read HACS's source.
- Switch on: the newest trial, or the real release once that is newer. Off: v12.0.0, also behind ten trials. AwesomeVersion orders beta.9 < beta.10 < v12.1.0.
- Way back: `update.install` with `version:` is supported and takes an older version.

## Readers of the newest `v*` tag
- From main's history (a trial is no ancestor): governance.yml, nightly.yml, tests/delivery_status.py, orchestrator_tick.py, enumerate_api_calls.py.
- By exact pattern: stamp.py `TAG_RE`, pages.yml (v12.0.0 picked with a beta and an rc listed first), d15_restart_gaps.py. fold_ledger.py is as the builder states. No other reader found.

## Not checked
- A real GitHub pre-release and a real HACS home. Red history of the range. VERSION, manifest, claim files, budgets and closures are untouched; main merges cleanly.
