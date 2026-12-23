Fix review: merge 5de35bf7b1e2fcbe3b754b0e953f33e91ae564bb

bus-nonce: 5cf2100e65f963febb7683dfa561b016
pending-ci: gate

Round 1, full review of the D6 brief rewrite (steps 1 to 3 of `## Method`) and one delivery row.

## Judgement

The rewrite states what its group asks: every enumerated unit gets a row, "outside the hand checks" is no exemption, and `check --plant` must exit 0. The rule is enforceable: `text_ledger.py check` exits 1 and names the unit when one is left unrowed. The owner's quotes in lines 1 to 17 are byte-identical, and each citation in steps 1 to 3 survives. No requirement was lost in the shortening. It agrees with `COMMON.md`'s `examined` and `not_reached` denominator.

## Findings

- `text_ledger.py` self-test does not pin the exit code of a failed plant. Replacing `rc |= 0 if refused else 1` with `rc |= 0` leaves all 19 checks green, because the arm's ledger also carries an orphan row, which gives exit 1 on its own. Step 3 now relies on that exit code. The file is unchanged here, so this does not block. Carry: dismissed: already open as #4627, held by R12-GOV-selftest-seat on the round-12 roster, which is not on main yet so the carry check cannot resolve either name
- `text_ledger.py` self-test does not pin the refusal of an `unverifiable` row with an empty `truth`. Relaxing the check to `false` rows only leaves all 19 checks green, and step 1 now asks for the reason in `truth`. The file is unchanged here, so this does not block. Carry: dismissed: older than this PR and in an unchanged file; the orchestrator can add it to #4627's group, R12-GOV-selftest-seat, whose roster is not on main yet
- Step 1 does not say that an unchecked `claim`/`unverifiable` row also needs a non-empty command and result. With only `truth` filled, `check` reports it malformed and exits 1. Carry: dismissed: the instrument names the missing field, and no round 11 ledger read here left either field empty

## Evidence

- RESULT head: the live PR head equals the reviewed head; body names the same head.
- RESULT merge-tree: exit 0 against origin/main c696b9e58040d25d704f583691d8702669dd70e4, and exit 0 against handoff/r12-eval-coverage at 0879a1a4a7dc2cf2dd22fbaaf3d60dd15d3a6161, which does not touch `D6.md`. The hot-file order named in the body has no textual conflict behind it.
- RESULT size: 33 lines and 1948 bytes at the merge base, 32 lines and 1943 bytes at the head; 486 tokens against a cap of 487. Corpus 72266 at the head and 72267 at the base (the body says 72267 and 72268, taken at an earlier base). No budget file is in the diff.
- RESULT text_ledger self-test: 19 checks, 0 failed.
- RESULT mutants (reviewer-built driver, `ev/mut.py`, on a copy of `text_ledger.py`): 5 mutants, 3 killed, 2 survive, unmutated control passes. This PR adds no production line, so none of these mutates its diff.
- RESULT omission probe: one of two units unrowed gives exit 1 with `unrowed=1`; both rowed with placeholders gives exit 0.
- RESULT round 11 figures: s3 units=3331 rows=1796 unrowed=1535; s5 units=3483 rows=1359 unrowed=2124 check_rc=1. Both match the body.
- RESULT rules_sync ok; structure ratchet passed; ci_predict predicts no red; ref_privacy exit 0; check_scopes unclassified=0 and D6 seats=11 universe=430; scoped select prints 1 script run, 43 scoped out.
- RESULT policy_lint: 0 errors at the base. The first run at the head printed 2 `required-contexts` errors, read from the live ruleset; an immediate repeat at the head printed 0, and the ruleset API returns `gate` from ruleset 23698884. Read as one bad API read, not this diff.
- RESULT tests/entities.py: CI's `tests / fast (3.14, 1/3)` job 158278303943 prints `ALL 3254 ENTITY CHECKS PASSED` at this head, matching the body. My own run did not finish: it hit its 1500 s limit on a one-core seat. It printed 58 `FAIL` lines, the planted arms that show a check can fail; CI's passing log prints the same lines, apart from one whose listed names differ (`a8:register_once`, see `ev/entities.txt`).
- RESULT claim files, `VERSION`, manifest version and notes heading: not in the diff. No fixture, card or `custom_components/` file is in it either, so the drift, D12-matrix, actuator and visual steps have no subject.
- RESULT red check answered: gate job 158371769180 logged "run(s) [51235865847] at this head are still being judged; their gate decides", and that code run concluded success. The body's answer holds.
- RESULT CI: classify printed `WAIT 5de35bf7b1e2fcbe3b754b0e953f33e91ae564bb pending: gate red: none` from the first read to 11:03 UTC, over 30 minutes of polling. No run was live at this head when its runs were listed (about 10:39 UTC): the last edit run, 51290900268, was cancelled at `prelude` and `gate`. `gate` therefore needs a new run to conclude; waiting alone will not turn it green. The code run 51235865847 concluded success.
- The figure "prepr exited at 600s" was not re-derived.
