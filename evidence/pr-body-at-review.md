Owner order (tvofi 2026-12-09): use prompt caching as much as possible. A cached prefix is shared only while the request text is byte-identical from its start, and `cloud_dispatch.py`'s event opened with the seat line naming the PR or topic and the head, so two seats of one role shared 22 to 28 bytes. Every event, whole prompt and published stub alike, now opens with `_role_block(role)`, built from the role alone: the footer ban, the setup line with the seat identity and the `role_pack.py` pack read first ("before anything below"), the role file (`ROLE_READ`), the role's standing lines (kernels, foreground wait, owed reds, the refusal line, frugal routing), then `SEAT_MARKER`. The seat line carrying the seat key, PR, head, nonce and topic, the role body and the brief or its PROMPT.md pointer follow. A published PROMPT.md is the seat's text below the marker (`seat_text`), so the stub's block plus PROMPT.md is the whole prompt byte for byte, and PROMPT.md's first line is still the keyed seat line that `cloud_relay.sh` reads with `head -n 1`. `token_ledger.parse_header` searches the whole first user message, so moving the key from line 1 to the seat line needs no reader change; its docstring and instrument page now say where the key is. `cloud_dispatch.py.md` states that a fire batch goes out within the cache lifetime of its first fire.

Every refusal and self-test check is kept; the line-order checks now read the seat line after the marker. Added: two seats of every role, whole and stub, whose every input differs (repo, PR, head, nonce, topic, brief, model, env, group) share every byte through the marker and first differ in the seat line; the five blocks are distinct, each with one marker, last; null control: an edit to one role's `ROLE_READ` line moves the pre-marker prefix of every seat of that role, whole and stub, and of no other role. The block reads no main sha. The pack each seat renders at its own checkout is what makes the shared prefix depend on the main sha.

Alternatives considered: (a) keep PROMPT.md whole, with the block at its top. That moves `cloud_relay.sh`'s and `owed_watch.py`'s first-line read and repeats the block in the seat's context, so it lost. (b) Keep the stub minimal and leave the block only in PROMPT.md. PROMPT.md arrives as a tool result after the per-seat stub, so no byte of it could be shared, and that fails the order. Cost of the chosen shape: the stub grows from 679/726 B to 2904/2791 B (fixer/reviewer, harness `lens`). That is the byte count the runner echoes. The fetched PROMPT.md shrinks by the same block.

## Head

`ea4a9fa0f925101e2d9d78fabf2495ce08768452` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

b2a3e991861d62b2f13162c005e5d1bf9e49e771 (merge base 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe = origin/main at measurement, 2026-12-09T00:45Z).

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 2d1d24a48c9c...HEAD --mutant 'tools/audit/seat/cloud_dispatch.py:738 LINE_REVERT' --cmd 'python3 tools/audit/seat/cloud_dispatch.py --self-test'` (publish_seat publishing the whole prompt as PROMPT.md): `PROOF tools/audit/seat/cloud_dispatch.py:738 LINE_REVERT: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- By hand, each against `cloud_dispatch.py --self-test`, reverted after:
  - M1, the key back on the event's first line (`block, rest = "", text` in `render`): 4+ FAIL, among them "two seats of one role ... share every byte up to and including the marker line" and "every role's prompt ends its seat line ... with its seat key".
  - M2, the stub without the block (`_pointer` returning `_seat_line(...)` first; also the updated `r10_seat_selftests_mutants.py` plant `cloud_dispatch-2`): 7 FAIL, among them the prefix check, the null-control check and "a published fixer's event is a stub: the role's block ...".
  - M3, the seat line before the block in `_prompt`: 4 FAIL, among them the prefix check.
  - M4, the head inside the block (before the marker): 2 FAIL, the prefix check and "the stub's block and PROMPT.md, byte for byte".

## Null control

At the base the shared prefix is the role word and the start of the subject (22 B fixer, 28 B reviewer; Figures). The harness prints a same-seat-twice control beside every pair: it shares its whole length (`shared` = `whole`). So a measurement that could not tell two seats apart would read `shared` equal to `whole`. The self-test's role-constant null control is above (`ROLE_READ` edit, per role).

## Figures

- Shared prefix of two seats whose every input differs, bytes, base → head (`python3 -I dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>`, base = a detached worktree at 2d1d24a48c9c, head = this branch):
  - reviewer whole: 28 → 2257
  - reviewer stub: 28 → 2257
  - fixer whole: 22 → 2411
  - fixer stub: 22 → 2411
  - Null at both ends: same seat twice shares its whole length (base 7388/726/4930/679, head 7549/2791/5088/2904).
- `python3 tools/audit/seat/cloud_dispatch.py --self-test`: 255 checks, 0 failed (base: 252).
- `python3 tools/audit/seat/token_ledger.py --self-test`: 18 passed, 0 failed.
- Scope (`tests/closure.py select --diff 2d1d24a48c9c`): `MODE: SCOPED -- 2 script(s) run, 38 scoped out`. Run: `tests/doc_claims.py` rc 0; `tests/entities.py` rc 0; `tests/harness_headers.py` rc 0 after `tools/pr/ci_predict.py --apply-inert` classified the new harness (`CI PREDICT: no closures, fast, governance or instrument red predicted`); `tests/layout.py` rc 0; `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Unpinned sites

prepr.sh's mutants step drew four survivors. All four sit in the self-test's own measuring lines, not in production code, and each is equivalent on every input the self-test builds:
- `cloud_dispatch.py:1425 CONST_SWAP` `.group(0)`→`.group(1)`: the subtracted key length shrinks by the 10 bytes of `Seat key: `. The stub's seat text stays far under the 1024 B bound (harness: under 0.5 KB), so the bound reads the same. Disposition: equivalent; the 1 KB bound is the check. Carry: dismissed: equivalent mutant of a test-side size bound
- `cloud_dispatch.py:2136 CMP_BOUND` `at >= 0`→`at > 0`: `find("\n" + SEAT_MARKER + "\n")` can never return 0, because the block's own lines precede the marker. Carry: dismissed: equivalent mutant, index 0 unreachable
- `cloud_dispatch.py:2141 CMP_BOUND` `block_end(x) <= shared`→`<`: two seats of one role always share the role word and `seat for ` after the marker, so the shared length is strictly past the marker end. Carry: dismissed: equivalent mutant on rendered inputs
- `cloud_dispatch.py:2151 CMP_BOUND` `<`→`<=`: an edited `ROLE_READ` line differs inside the block, so the first difference is strictly before the marker end. Carry: dismissed: equivalent mutant on rendered inputs

## Red checks

- `tests / nightly-status`: unrelated to this diff. It reads the last concluded scheduled nightly on main (run 47957158879, `slow` failed on main head 86974a4); the fix for main's nightly is in flight in #4183, outside this pull request.
- `gate` (job 147982534152): unrelated to this diff. It refused with "run(s) [48208441628] at this head are still being judged; their gate decides", because the code run at this head had not concluded. Gate run 48212052715 at this head re-judges once that run concludes.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


