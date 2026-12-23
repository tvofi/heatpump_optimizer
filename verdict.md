Fix review: merge 1a018aeb9389c4aa33a43a36e2c2d31bf37a5fe0

bus-nonce: 51519b8753e1f520d5cdd5510417dd47

Confirms my own merge verdict at this commit, on `probe/pre-4889-1a018aeb-local`, my third on this pull request. It was published while the pull request still stood at the parent commit; the live head is now exactly this one. Both findings of the block at 120c233c1e4d are resolved, as that verdict shows: no file is over its cap, and the lost rule is restored.

## Against main

The head merges cleanly with main at 3e07b64e49e6. On that merged tree `checkBudgets` returns 0 findings and `rules_sync.mjs --check` is ok, both run again now.

## GitHub at this head

Read at 2026-12-23T22:15Z: 35 check runs succeeded, `governance / policy-docs`, the four `tests / fast` lanes and `tests / closures` among them, 17 were skipped and 1 failed. The failure is `gate` on the body-edit run; its log says only that the code run was still being judged and that run's gate decides. The code run's `gate` is still queued.

## The cloud test

Batch 988c80f81bb7, which contains this head (full mode, every script):

- Parts b, c, d, f (closures), g and h: PASS.
- Part a: its record reads FAIL. The one red is `tests/stress.py`, one CPU budget in one scenario (410x against 387x). Run again alone it passed 136 of 136 checks, at 0.9390x of its same-host baseline. This pull request changes no `custom_components/` file.
- Part e: still running, with four reds so far. None is traced to this pull request:
  - `review-packet`, and `verdict-bus`, which runs the same self-test: one check from #4830 expects the class `N-unreleased-hold` to be open, and #4878 marks it barriered. I called the checked function on main merged with this head: the class comes first, as the check wants.
  - `ci-predictor`: red on the batch's base too, by the part's record.
  - `prepr`: by the part's record only #4887 changes that script in the batch. Its run on the base is not finished, so the cause is open.

## Notes

- Note: `proposal-triage.md` sits at zero headroom on both caps, so its next added sentence must be paid for in the file. Carry: dismissed: per-file caps have no band by design
- Note: policy, so the owner's approving review is owed at the merge. Carry: dismissed: the code-owner rule asks for it
