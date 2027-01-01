Fix done: 5ce30743b18ed94128e6546605964264c73648b7

Group R13-GATE-test-box. Code: refs/heads/handoff-wip/r13-gate-test-box, eight commits on #5797 at dce92da203c5 (4a46bc9b7c29 plus the bot's closure re-record). BODY.md and TITLE.txt are beside this file. The body passes `prepr.sh --body-check`. No pull request, no comment.

**Built:** `tools/ci/record.py`, the one format, writer and reader of the test box's signed record, its self-test, its step in governance.yml and its entry in the push registry. Nothing calls the reader, so no merge decides by a record.

**Shown refused, each beside the same record without the fault, which is taken:** forged (another key, the head's own key, a changed byte, a signature for another purpose, a green record copied over a red one), missing (no record, a number gone, a field, row, log, end mark or signature gone), stale (head moved, base branch changed, base too old or not on its branch, scripts or pins changed since). 131 checks, real branches and a real key. 269 records with a field left out or strange: only the whole one is believed. 192 of 196 mutants killed, the other four change nothing.

**Design review, step 4:** points 8, 9 and 10 are answered. Its own sequences are wrong in 3 of 5 on the design's model; those three are refused here.

## What you need to know
1. **Step 4 of the design was never approved** (revise at probe/pre-t-review-r13-gate-three-v3), and it waits for the trial and the timed full set. I built only the part that decides nothing. Letting `gate` accept a record needs its own approval.
2. **"F2" in the brief:** I found no text on origin that says what F2 is. I took it as the record of step 4. If it means more, that part is not built.
3. **Not built, with the reason:** `owed.py` (needs the end mark of `tests/run.sh`, which is R13-GATE-one-door's F7); the box service (no host and no key chosen); `gate` reading records (one-door).
4. **The roster's two files did not need a change:** `sweep.py` already re-runs a cancelled run's gate, CODEOWNERS already holds `/tools/ci/`.
5. **For the owner, later:** the public key at `tools/ci/record_signer.pem`, and a GitHub rule on `record/**` against deleting and updating. Until both exist every record is refused; today GitHub has no rule there.
6. Three carries to R13-GATE-one-door stand in the body. They are not in its brief yet: this seat may not push to the roster.

Code-owned files: `tools/ci/record.py`, `tools/ci/record_selftest.py`, `.github/workflows/governance.yml`.

**Checks:** entities (3,533), class_ratchet, harness_headers (123), doc_claims, structure, no-copies, field_coverage, agreement, policy_lint, ratchets and the pin check (empty scope) pass. No budget raised. Architecture score: dS +0.0000. The repairs branches touch none of these files.
**Not run:** the whole suite (`MODE: FULL`, as a file under tools/ci/ changes the gate; left to CI), the new workflow step in Actions, a macOS machine (its own openssl may not sign this way). entities, class_ratchet, doc_claims and the policy checks ran before the last commits, which change only record.py, its self-test and the recorded read set.
