The DX0 owner-only probe (`tools/audit/seat/owner_only.py`, `probe`) refused every session started by the Claude Code CLI, because the CLI sets `CLAUDE_CODE_MESSAGING_TOKEN`, its local session-messaging inbox token, in every shell it starts, and the name ends in `TOKEN`. Owner order (tvofi 2026-12-12), group R11-OWNER-ONLY-MESSAGING-TOKEN: the probe's environment check exempts exactly that name, as the named constant `MESSAGING_TOKEN` compared by equality (no pattern, no prefix), with a comment giving the reason: the token reaches only local sessions on this machine, never GitHub. The `TOKEN_VAR` arm is unchanged and never matched the name. Every other credential-named variable stays refused, near misses included.

**Residual:** a DX0 session can still send messages through `CLAUDE_CODE_MESSAGING_TOKEN` to other Claude Code sessions on this machine. The docstring's "WHAT THE PROBE CANNOT SEE" and `tools/audit/seat/instruments/owner_only.py.md` now say so. Carry: dismissed: the residual the owner order (tvofi 2026-12-12) accepts with the exemption

**Merge:** this is a security control. It merges only on tvofi's own approving review, never a mandate review.

## Head

5511b78b13bd3798b70158d9cc036e77327a2190, on origin/main 67722f94e4f809e1cd3de5413ab5781a52310de7 (2026-12-12T20:31Z).

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/audit/seat/owner_only.py:242 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/owner_only.py --self-test --no-mutants'` printed `PROOF tools/audit/seat/owner_only.py:242 LINE_REVERT: killed by tools/audit/seat/owner_only.py, which the diff changed; green on the head and on an inert edit`.
- The self-test's `MUTANTS` table gains four entries, each killed by its named case in `python3 -I tools/audit/seat/owner_only.py --self-test`: `messaging exempt dropped` (the equality check removed; killed by "the CLI's local messaging token"), `messaging exempt as a prefix` (`name.startswith(MESSAGING_TOKEN)`), `messaging exempt as a pattern` (`(?:.*_)?MESSAGING_TOKEN`, any case) and `messaging exempt by segment` (any name whose segments are a subset of the exempt name's), the last three killed by "near misses". The existing `credential class` needle was updated to the new condition and stays killed.
- Every mutant `mutant_run.py --diff` draws on the diff's lines of `owner_only.py`, run under `--cmd 'python3 -I tools/audit/seat/owner_only.py --self-test'` (the 16 that `--list` prints): none printed `SURVIVED`, exit 0. Under `--no-mutants` the first run left 8 survivors, all in the self-test (corpus lines, deleted cases, the `MUTANTS` table); the corpus is now pinned by naming one member of each family, and a deleted case or table is killed by the mutant entries that name it.

## Null control

At the base (`git stash` of the fix, test kept), the self-test prints `FAIL probe null: the CLI's local messaging token, by its full name, is refused nothing`: the probe refused `CLAUDE_CODE_MESSAGING_TOKEN`. The near-miss case fails there too, in its "beside" arm only, because the exempt name then adds its own refusal line. At the head, every case passes, including: each near miss (`near_misses()`: lower/title case, a plural, a trailing or leading segment or letter, `-` and `.` delimiters, each non-final segment dropped, an `X` segment inserted at each position, plus `GH_TOKEN` and `FOO_TOKEN`) is refused with exactly one line naming it, alone and set beside `CLAUDE_CODE_MESSAGING_TOKEN`. `CLAUDE_CODE_MESSAGING_TOKENX` is not credential-named at the base (the segment `TOKENX` runs on past `TOKEN`, the existing "runs on into a longer one" rule), so the self-test pins it as not refused at the head, alone and beside the exempt name, rather than as refused.

## Figures

- `python3 -I tools/audit/seat/owner_only.py --self-test`: `owner_only self-test: ok (with mutants)` at the head.
- `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 0 script(s) run, 41 scoped out.` (no changed file is in any measured closure; the instrument self-test above is this diff's check).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget file touched.

## Red checks

none

## Forward-carry

none

## Friction

- brief-closure-check: stale: the brief's `python3 tests/closure.py check` exits 2 at origin/main (`--in-dir` is required); no file was added, so the classification it would check is unchanged. Carry: dismissed: brief text only, no tracked file carries the command
- brief-null-control: contradiction: the brief listed `CLAUDE_CODE_MESSAGING_TOKENX` among names that stay refused; at origin/main the probe never refused it (`TOKENX` is not a credential word), so it is pinned as unchanged (not refused) and the prefix mutant is killed by `CLAUDE_CODE_MESSAGING_TOKENS` and `CLAUDE_CODE_MESSAGING_TOKEN_X` instead. Carry: dismissed: brief text only, the self-test pins the tree's behaviour

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
