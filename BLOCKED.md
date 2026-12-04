# BLOCKED: fixer-r11-owner-wood-cost-saving (dispatch d5d30930ee6b)

Question: handoff/r11-owner-wood-cost-saving moved to b13c6c2b1d14 (a different chain, built on 2b2dad0cbd) while this seat worked from the brief's PR head; is this seat's head 282edbdfa1dc wanted, or is the topic closed on b13c6c2b1d14?

This seat did not push over it. Its head 282edbdfa1dcd0df1469dbcd9192bb7aff379d44 is two commits on mutation-autofix's 72fcdd678404, carried in `BLOCKED.patch` (`git am` onto 72fcdd678404). The push to `handoff/` was refused as non-fast-forward, and no handoff-body was pushed.

At 282edbdfa1 (merge base e648b60aaeb6), measured in this seat:
- `tests/doc_claims.py`: `ALL 449 checks PASSED` after the wood-floor comment at `tests/features_surface.py` was split into sentences of at most 40 words.
- Mutation: features_surface.py at ec85b3445cb1 let `ledger.py:457 BOOLOP`, `ledger.py:221 CMP_BOUND`, `optimizer.py:3164 BOOLOP` and `wood_fuel.py:661 GUARD_OFF` survive. Four new checks kill them. `tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_surface.py` printed `PIN KILLED: 11 pinned, 0 left unpinned`, and then `1044 unpinned site(s) ... 1044 at the ratchet base`. That run's null control was `ledger.py:40 NULL_COMMENT survived`.
- `tests / replay`: `synthetic-dhw-only.json` cpu_ratio was run six times each on one container, head and base interleaved. Head (ec85b3445cb1 code) read 2.0222 2.2044 2.2794 2.3517 2.3718 2.5702, median 2.316. Base e648b60aaeb6 read 1.9012 2.5473 2.5697 2.6691 2.747 2.9765, median 2.619. The head is not slower than the base, and the head adds no production code.
- `PRE-PR: 282edbdfa1dcd0df1469dbcd9192bb7aff379d44 ... rc=0` (scoped, then text-only).

Also found: before this seat started, `handoff-wip/r11-owner-wood-cost-saving` held 1003ab79453f from another live seat. The two seats ran one topic at once.
