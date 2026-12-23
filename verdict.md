Fix review: blocked 65bbd929daa9a909bde0a3d0540126850a9e1f7e prompt-contradiction: every cloud role is told to push to cloud-telemetry and, later in the same prompt, never to write to any branch except its return refs

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip.

## Blocking

1. **The rendered prompt forbids what the new line asks for.** `TELEMETRY_LINE` tells each seat to publish to `refs/heads/cloud-telemetry` at exit. `_prompt` still ends every role's text with "Never write to any branch except your return refs", and the reviewer's body also says "push nothing else". Rendered for all five roles (ev/prompt-contradiction.txt): reviewer, fixer, probe, designer and design-reviewer each carry both instructions. The prohibition is the later and the more absolute one, so a seat that obeys it publishes nothing and the cloud rows this card exists for stay unread, while a seat that obeys the first breaks a stated limit. The self-test passes because it reads the role block alone, never the whole prompt.

   Repair: name the telemetry ref in the `refs` allowance `_prompt` builds and in the reviewer's "push nothing else", and add a check over the full rendered prompt of every role that no limit on pushes omits it.
   Carry: R12-EVAL-CLOUD-TRANSCRIPTS

## Notes

- Note: session-id-published: the card allows nothing beyond usage counts, but the raw session id is published in the `session` column, in `session_key` and in the path. The repository is public. `validate_cloud_tsv` and `session_key` both accept a bare web-session id, which is the part of a session link that `ref_privacy` exists to refuse; the link's address is all that is missing (ev/privacy-probe.txt). I did not establish which form the variable takes in a cloud seat. A push cannot be taken back, so always storing the hashed key, which `session_key` already computes for long ids, is the safer choice, and the ledger needs only a stable key. Best made in the same repair. Carry: R12-EVAL-CLOUD-TRANSCRIPTS
- Note: address-in-label: a `seat` value shaped like a mail address passes the validator. The labels come from the dispatcher, so this needs a wrong dispatch first. Carry: R12-EVAL-CLOUD-TRANSCRIPTS
- Note: ref-retention: `prune_refs.py` has no rule for `cloud-telemetry`. A ref with no pull request is its residue case, archived as a tag and then deleted. The host keeps the token rows it already collected, but `cloud-yield.json` is rewritten from the ref alone and would lose its history. Carry: R12-EVAL-CLOUD-TRANSCRIPTS

## What was checked and holds

- What is published is otherwise limited as the card asks: token counts per day and role labels in `tokens.tsv`, counts in `yield.json`. Refusal text, commands and workflow names are left out, and a self-test plants each in a transcript and looks for it in the pushed blobs and commit message.
- A host path in any column is refused on publish; an invalid entry is skipped on collect.
- An absent ref reads `absent` and an unreadable one `unread`, neither as 0, and an unreadable remote keeps earlier rows.
- Collecting reads through a scratch repository and leaves the checkout's own refs alone.
- `token_ledger.py --self-test --no-mutants`: 44 passed, 0 failed. `session_yield.py --self-test --no-mutants`: 44 passed, 0 failed. `ref_privacy.py --check`: 0 refused. (ev/self-tests.txt)
- No budget, `VERSION`, manifest version, notes heading or claim file is touched. The tree merges cleanly with the heads of #4887, #4888 and #4893.

## Not run

- The self-tests of `cloud_dispatch.py` and `beat_jobs.py`, and the mutant arms of the two self-tests above: not run.
- `tests/entities.py` and the full gate: not run. pending-ci: gate

RESULT roles_with_contradicting_push_rules=5
