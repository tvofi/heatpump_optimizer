Fix review: merge 573dd2aa107d2d7ba64998bf79d2b89fc33bfb61

bus-nonce: 38d23a2a457e8a4dbaf9fd8c7c42015f

pending-ci: gate

A delta from 209e438446e8, which another reviewer gave merge (`probe/pre-4899-r4-209e4384`). That verdict stands for the change itself. Nothing blocks on code, tests or harness. Body read at `handoff-body/r12-owner-home-path-r5` ec3bffb361; it names this head.

## This head: one merge and two commits on a1a526e37014

Body read at `handoff-body/r12-owner-home-path-r6` 5efb3010b1; it names this head.

- 11c49c004b merges main 29be5a78490e. `git show --remerge-diff` shows no hand resolution. The change's own patch is the same in every file but the two below.
- d519e239bf lists `token_ledger.py` in `ref_privacy.py`'s `UNREAD`, with the reason that its publish is read elsewhere. Read in the code, the reason is true: its one publish is `cloud_dispatch.publish_tree_updates`, which calls `_content_refusal` on the commit before the push, and its own two push lines stand in the self-test and go to a local origin.
- 573dd2aa10 adds a self-test arm that holds that reason. With the file's own validator off, a planted row must be refused at the push by both readers together and by `content_guard.py` alone, the ref must not move, the refusal must not print the path, and a clean row must land. So the arm fails if the reason stops being true.

Run at this head: `ref_privacy.py --check`, rc 0, 37 files with a push site, 0 refused. It merges with main 744e9a7735 without a conflict.

Not finished: `token_ledger.py --self-test`, stopped at 230 s on a loaded host before it reported. The author reports 69 of 69, and the new arm red with the refusal in `cloud_dispatch.py` taken out. The cloud test owes both.

Everything below was written for a1a526e37014.

## The delta: two merges

- aebb96f8f3 brings in the live head dfa75e936b. Its tree changes nothing and it has no hand edit, so the push is a fast-forward.
- a1a526e370 brings in main b669484abf. One hunk is resolved by hand, in `ci_probe.py`'s `do_push`: `content_guard.refusal` runs first, then `self.budget()`, which #4887 made of the old rate check. Both sides are kept whole and nothing else in the function moved. A push that may not be published is refused before the first API call, and the self-test holds that by counting the calls.
- `tests/closures.json` is the driver's set merge; `content_guard.py` stands in the closures of `entities.py` and `class_ratchet.py`.
- The change's own patch, per file, against its merge base before and after: the same in every file but `ci_probe.py`, where the difference is the context of that hunk.
- No version, notes, golden, budget or `custom_components/` file is touched.

## The guard, with one path planted at a time

Scratch repositories only, a made-up account, no network transport. Each control without the path passes.

| where the path stands | result |
|---|---|
| file: the host's own home, another host's home | refused |
| file: a line a later commit takes out | refused |
| a new file's name | refused |
| commit message, and the message argument | refused |
| ref name: the dash-mangled home, the account alone | refused |
| comment body, and a body pushed as a file | refused |
| the installed hook on a plain `git push`: file, commit message | refused |
| the arrivals scan, a leak pushed past the hook | named |

No refusal prints the matched text: the planted path appears in none of the outputs.

## What this pull request publishes

Read: every new blob, file name and commit message of the branch over main, each commit and not only the last, and the body ref. No line is refused by the guard that main does not already hold in the same file, and no home path with an account name is spelled anywhere. The self-tests print none either.

## Run at a1a526e37014

Exit 0 each: the self-tests of `content_guard.py`, `ci_probe.py` (65 checks), `ref_privacy.py` (168) and `origin_scan.py`; `ref_privacy.py --check` (36 files with a push site, 0 refused); `throwaway_git.py --check` (0 refused); `agreement_py.py --restore` (0 missing); `selftest_scope.py static` (0 problems); `closure.py no-copies`.

Not run: `owner_only_channel.py`, stopped after 100 s without a result; `prepr.sh --self-test`, `ci_predict.py --self-test`, `tests/entities.py`, `tests/class_ratchet.py`, the suites, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: code-owned files are changed (`governance.yml`, `tests/closure.py`, the session-start hook, `stamp.py`), so the owner's approving review is needed. Carry: dismissed: stated in the body
- Note: two residuals, neither from this delta, went to the coordinator directly. Carry: dismissed: handed over by message
