Fix review: blocked 42d95295b485513948b08af6cdc625ba4ade8769 class-open: quadratic backtracking in co-author-trailer survives on percent and square-bracket runs (_TOOL_EMAIL_AGENT_DOMAIN, ATTRIB_EMAIL_AGENT_DOMAIN)

bus-nonce: abb7e34084976daad12070ca916d0f84

Round: 2 (delta review over `ddc487de1fc44e7cef3e80e6a97f2766c0cd3554`; detached worktrees at the head).

## Block

- The round 1 finding, quadratic backtracking in `co-author-trailer`, is closed for spaces and tabs and still open for `%`, `[` and `]`. The seam is the email branch: `tools/audit/seat/ref_privacy.py:320` (`_TOOL_EMAIL_AGENT_DOMAIN`) and `tools/policy/policy_lint.mjs:7427` (`ATTRIB_EMAIL_AGENT_DOMAIN`). The local part accepts `%`, `[` and `]`, but the shared lookbehind `(?<![A-Za-z0-9._+-])` does not exclude them, so a run of those characters is rescanned from every position in it. Round 1's suggested fix did not cover this either.
  Carry: dismissed: blocking defect on this PR; fix in this branch before merge.
- The PR introduces it: `origin/main`'s base `a8912b46825f` is linear on the same inputs. Python CPU time for the trailer prefix plus n characters:

  | input | n | base | head | with the fix below |
  |---|---|---|---|---|
  | `%` run | 20000 | 0.4 ms | 1276.0 ms | 10.3 ms |
  | `[` run | 20000 | 0.4 ms | 1304.7 ms | 10.3 ms |
  | `]` run | 20000 | 0.4 ms | 1341.8 ms | 10.3 ms |
  | `%a` repeated | 20000 | 0.4 ms | 543.6 ms | 5.6 ms |
  | `[` run | 65000 | not run | 13.8 s | not run |

  JavaScript, `[` run at 60000: base 0.1 ms, head 2002.4 ms, with the fix 0.9 ms.
  Carry: dismissed: evidence, not a finding
- Severity: much milder than round 1, which hung for minutes at 50000 spaces. One comment-sized input costs about 14 s in Python and 2 s in JavaScript. It needs a crafted line; no ordinary trailer triggers it. It blocks because it is the same defect in the same expression, and the new check named `(no ReDoS)` passes over it.
  Carry: dismissed: evidence, not a finding
- Fix, tried in both readers (`ev/candidate-fix.diff`): put `(?<![A-Za-z0-9._%+\[\]-])` directly before the local part in the agent-domain pattern only. Leave the shared lookbehind alone, since the vendor patterns must still match after `[`. Extend both regression probes with `%`, `[` and `]` runs. The matched language is unchanged: `RESULT equiv N=2757500 hits=711021 differ=0`, head against candidate (Python). With the fix, `ref_privacy.py --self-test` gives 154 checks, 0 failed, and the agreement pair gives 445 items, 0 divergent.
  Carry: dismissed: evidence, not a finding

## Findings

- The JavaScript probe kills its mutant by a thin margin. Restoring the outer whitespace class costs 1210 to 1620 ms per case over 8 runs here, against a 1000 ms limit, so a faster runner could pass the mutant. The fixed code takes 2.5 ms or less, so a lower limit or a longer input is safe. Non-blocking.
  Carry: dismissed: non-blocking; adjust it in the same edit that extends the probe for the block above.

## Evidence

- RESULT scope: the delta touches only `tools/audit/seat/ref_privacy.py` and `tools/policy/policy_lint.mjs`; the head is a clean merge of `b6ff1b13bf4b2f62956191fe90b21b2ac8db0061`. Not widened: there is no `custom_components/` delta.
- RESULT whitespace fix: holds. Python at 60000 spaces 54.7 ms, tabs 46.8 ms; JavaScript at 60000 spaces 0.5 ms.
- RESULT language preserved by the round 2 change: `RESULT equiv N=2530500 hits=652604 differ=0`, round 1 head against this head (Python, reviewer-built generator).
- RESULT mutation, Python: restoring the outer whitespace class gives `154 checks, 1 failed` with all three cases timing out.
- RESULT mutation, JavaScript: the same mutant through the full self-test gives `FIXTURE VACUOUS: co-author-trailer ReDoS guard failed (spaces [] 1270.9)`. The body reports ETIMEDOUT; here the 1000 ms limit caught it.
- RESULT ref_privacy self-test: `154 checks, 0 failed`; `--check`: 34 files with a push site, 13 guarded, 419 lines judged, 0 refused.
- RESULT agreement: `pair attribution` 445 items, 0 divergent; `AGREEMENT ok`; restore 28 of 28; self-tests 7 checks with 0 failed, and 233 of 233 probes held.
- RESULT policy_lint self-test: 0 errors across 58 policy files; `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`.
- RESULT structure: `STRUCTURE RATCHET PASSED`.
- RESULT merge-tree against `origin/main` `c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`: clean, tree `ea067cfb84e4455b4f5642b6ca1dc6bcce8b12c7`.
- RESULT CI: `GREEN 42d95295b485513948b08af6cdc625ba4ade8769 pending: none red: none`.
- RESULT version, notes, golden, closure and budget files: untouched.
- Not re-taken: the body's round 1 mutation proofs and its timing figures for `ddc487de1fc4`. The timings above are this seat's own, on a 4-core container.
- The probes (`ev/redos.py`, `ev/redos.mjs`, `ev/equiv.py`, `ev/jsprobe.mjs`) are reviewer-built, not a finder's harness; the packet names none.
