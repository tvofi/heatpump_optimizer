Fix review: merge 2c7cf89e37b1da0f786e519eb965253f9bc09b3c

Round 2, the bug-cause sentence. Read: only the difference from the reviewed head 7b828bab1118c8b156f076648f1a4ec73e5d7751, one file, `fix-review.md`, and the new body. The owner's approval of the policy text is still owed.

- Point 1, resolved: the sentence ends step 11 again, so an outside contributor's reviewer, who runs steps 1 to 17, is asked for the cause too. It stands once in the file.
- Point 2, resolved: the command carries `<base> <head> --files <its files>`, the form the instrument accepts.
- The body names this head and the sentence's place.
- RESULT policy_lint 0 errors in 58 files; `fix-review.md` 139 of 140 lines, 2676 of 2775 tokens; rules_sync --check, brief_lint and --pr-body pass.
- RESULT merges cleanly into main 33fe6194ce6a. Not read: red history (no token).

- Note: the branch stands on R13-POLICY-standin (e6bae18a88a2) and lands after it. dismissed: BODY.md says so.

Docs: none owed.
