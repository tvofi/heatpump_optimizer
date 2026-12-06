Fix review: merge d2705abb3859c8041c3fd8c374da6fbbbeb35e0c

bus-nonce: 9a8a8bb93d5ddcc4501ef5c747667495

## Scope

Round 1, full review (no prior verdict). Ledger-only diff: two `killed_by` pins for `custom_components/heatpump_optimizer/prefill_offer.py` and the delivery line. No production, test or budget file changes; `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty (contract current).

## Evidence

- RESULT mutation proof (step 1), by hand at the head, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: null rc=0 (ALL 765 checks PASSED); `prefill_offer.py:84` RETURN_DEL (`pass`) rc=1, 3 FAIL, the three checks the body names; `prefill_offer.py:101` GUARD_OFF (`if False:`) rc=1, 1 of 765 FAILED, "with the switch on the wizard offers the pre-fill, asking which device to read". Each fails for the pre-fill offer behaviour the pin claims. Logs: ev/null.log, ev/qualifies_RETURN_DEL.log, ev/offered_GUARD_OFF.log.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/config_flow_steps.py` ran SkylakeX Haswell Sandybridge Nehalem; red on none (ev/kernels.log).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). No pinned test added, so none can pass with a fix reverted.
- RESULT figures: at the current merge base 8a9c9a5e5 `prefill_offer.py:84 RETURN_DEL` and `:101 GUARD_OFF` read UNPINNED; at the head both read `pinned`, line 103 RETURN_DEL `pinned` at both ends. Unpinned totals here RETURN_DEL 108 -> 107, GUARD_OFF 299 -> 298: the same -1 per operator the body states; the body's absolute totals (109 -> 108, 302 -> 301) were taken at its stated base f6ac703681 and main has since moved, so the absolutes are not re-derived at that base, only the deltas. `closure.py select` prints `MODE: SCOPED -- 1 script(s) run, 39 scoped out.`; `structure.py`: STRUCTURE RATCHET PASSED (ev/figures.txt).
- RESULT D12 (owner order): no `custom_components/` or `www/` line changes, so no axis is reached; null control is the byte-identical production tree.
- RESULT claim files / VERSION / manifest / notes heading: untouched by the diff.
- RESULT merge: `git merge-tree --write-tree origin/main d2705abb` exit 0.
- RESULT CI: `merge_train.py classify d2705abb3859c8041c3fd8c374da6fbbbeb35e0c --pr 4135` printed `GREEN d2705abb3859c8041c3fd8c374da6fbbbeb35e0c pending: none red: none`. The one red in the packet digest, `tests / nightly-status`, is not in the `owed-reds` set, so it is owed no answer and blocks nothing.
- RESULT review_packet refused `head-ready` only because its live-head read uses GraphQL (HTTP 403 in this session); the head was read over REST instead: PR #4135 head is d2705abb3859c8041c3fd8c374da6fbbbeb35e0c, author hpo-author[bot].
- Finder's harness: none named; a mutation pin's harness is the mutant driver, re-run above.

## Findings

none
