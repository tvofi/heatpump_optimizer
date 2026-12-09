Fix review: merge ea4a9fa0f925101e2d9d78fabf2495ce08768452

bus-nonce: b4eb31c114f81da95cc17f7910797723

## Evidence

Round 1, full scope (no reviewed head). The diff reaches no `custom_components/` or `www/` path, so the D12 matrix and the per-kernel re-run do not apply. Role contracts on main have not drifted from the merge base: `git diff <merge-base>...origin/main -- dev/governance/roles/` prints 0 lines.

- RESULT: the fixer's harness `dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>` gives the bytes two seats share. At base 0f62c9d2 it prints 28/28/22/22 and at the head 2257/2257/2411/2411 (reviewer whole, reviewer stub, fixer whole, fixer stub). That is every figure the body quotes. The null control (the same seat rendered twice shares its whole length) prints 7388/726/4930/679 at the base and 7549/2791/5088/2904 at the head, which also matches the body (ev/prefix-harness.txt). The body measured against 2d1d24a; at the packet base 0f62c9d2 the numbers are identical. The harness was built by the fixer, not a finder, and it is committed. The finding is the owner's 2026-12-09 order, which comes with no finder harness.
- RESULT: `cloud_dispatch.py --self-test` prints 255 checks, 0 failed. `token_ledger.py --self-test` prints 18 passed, 0 failed (ev/selftests-head.txt).
- RESULT: I ran 14 targeted mutants of my own against `cloud_dispatch.py --self-test` (ev/mutants.txt), and 13 are killed. Each killing failure states the reason the fix gives:
  - publishing the whole prompt as PROMPT.md: 3 FAIL;
  - the key back on line 1: 9;
  - the stub without the block: 7;
  - the seat line before the block: 11;
  - the prompt without the block: 15;
  - `seat_text` returning its input unchanged: 6;
  - the frugal line, kernels/foreground lines, owed-reds line, stop-channel line, ROLE_READ, the marker and the setup line, each dropped from the block: 1, 2, 1, 1, 4, 8 and 5 FAIL.
  The one survivor removes the prose words "before anything below" from the pack sentence. That is wording, not behaviour.
- RESULT: the vacuous probe (`proto/vacuous-probe`) prints `PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). The body's four survivors are all self-test measuring lines, and each is dispositioned in the body as equivalent. I checked them against the code, and the reasoning holds: the marker index cannot be 0, the marker end lies strictly inside the shared length, and a ROLE_READ edit differs strictly before the marker.
- RESULT: consumers of the moved key and of PROMPT.md still work at the head:
  - `token_ledger.HEADER` is `re.M` and searches the whole first message;
  - `cloud_relay.sh:988` reads PROMPT.md with `head -n 1`, and its first line is still the keyed seat line;
  - `owed_watch.py` reads the tip note's first line;
  - `review_packet.py`'s carry read needs the brief, which stays in PROMPT.md.
- RESULT: no content is lost per role. ROLE_READ, KERNELS/FOREGROUND (fixer and reviewer only), OWED_REDS and the stop-channel tail moved into the block, and the self-test's null-control checks for them still pass. A stub plus its PROMPT.md equals the whole prompt byte for byte, which the self-test checks.
- RESULT: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge-tree.txt). The diff does not touch VERSION, the manifest, RELEASE_NOTES.md, the golden and claim files or any `*budgets.json`.
- RESULT: the head moved from b2a3e991 (where the body measured) to ea4a9fa0 through a merge of main and the delivery row. The PR's own diff is otherwise byte-identical (ev/head-delta.txt). `tests/closure.py select --diff 0f62c9d2cc74` prints `MODE: SCOPED -- 2 script(s) run, 38 scoped out.`
- RESULT: the instrument page says the pacer never spreads a batch. That is consistent with `FIRES_PER_WINDOW = 3` (cloud_dispatch.py:892) and its sliding-window hold.
- CI: `merge_train.py classify ea4a9fa0f925101e2d9d78fabf2495ce08768452 --pr 4187` prints `GREEN ea4a9fa0f925101e2d9d78fabf2495ce08768452 pending: none red: none` (rc 0, ev/classify.txt).
  - The only failing check run is `tests / nightly-status`, which is not in the `owed-reds` set (ev/owed-reds.txt).
  - The body's `## Red checks` answers the earlier `gate` red. The `gate` run is now green at this head.
  - CI's instrument-self-tests is green. I am citing it, not re-running it, for the `r10_seat_selftests_mutants.py` plant `cloud_dispatch-2` that this PR re-anchors.
- RESULT: the review packet refused `head-ready` because `classify` could not read GraphQL at render time. The classify I re-ran afterwards read the head as GREEN.
