Part p1 of the #4062 split (R11-CARRY-PREDICT), by fixer.md step 5: `roster_lib.GROUP_NAME`, the group-id shape, plus its arm in roster_lib's own self-test, and nothing else. `pr-contract` restores `tools/audit/seat/roster_lib.py` from the base commit and runs the head's `tools/audit/carry_audit.py` against it, so #4062's `carry_audit.GROUP_TOK`, which reads `roster_lib.GROUP_NAME`, fails at every #4062 head until this is on main. #4062 is p2: its readers (carry_audit, plan_page, review_strength, size_durations, replan) are handed off once p1 is on main. p1 changes no behaviour by itself: nothing on `origin/main` reads `GROUP_NAME` (Figures).

The added `GROUP_NAME` line and its comment are byte-identical to e17de68bb5's (the #4062 code on the second parent of handoff-wip/r11-carry-predict): `git diff e17de68bb5 54b0cadd0db0527c7a013deaf8bf39f3a80a62a9 -- tools/audit/seat/roster_lib.py` changes 10 lines, the self-test arm's 10 added lines.

The roster's carries on R11-CARRY-PREDICT (origin/handoff/audit-r11-roster), against this part:
- Carry 7 (`carry_audit.GROUP_TOK` routes no group id with a lower-case segment): p1 lands only its shape, `roster_lib.GROUP_NAME`; `GROUP_TOK` and the other readers are built in #4062 (p2).
- Carry 0, Carry 1, Carry 2, Carry 3, Carry 4, Carry 5, Carry 6, Carry 8, Carry 9, Carry 10: nothing in p1; each is built or answered in #4062 (p2), handed off once p1 is on main.

## Head

54b0cadd0db0527c7a013deaf8bf39f3a80a62a9, over origin/main e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e (measured 2026-12-03T23:49Z).

## Mutation proof

Failing test first: the arm was added before the shape existed; `python3 tools/audit/seat/roster_lib.py --self-test` died with `NameError: name 'GROUP_NAME' is not defined`.

The added line is not a 1:1 revert target (an added line), so it is mutated by hand with `sed -i 's|^GROUP_NAME = r".*"$|<mutant>|' tools/audit/seat/roster_lib.py`, then `python3 tools/audit/seat/roster_lib.py --self-test`:

- base shape, `GROUP_NAME = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+"` (the pattern carry_audit's `GROUP_TOK` holds on main): `roster_lib self-test: 134 checks, 1 failed` / `FAIL GROUP_NAME matches a group id of every feature its readers route (got: ['R11-SEAM-store-cells', 'R8-I1a', 'R9-F1.10'])`.
- permissive, `GROUP_NAME = r"\S+"`: `roster_lib self-test: 134 checks, 1 failed` / `FAIL GROUP_NAME matches no prose word, undashed id or broken id (null control) (got: ['CI-only', 'R11', 'r11-a', 'R11-', '-R11-A'])`.

## Null control

At the head, unmutated: `roster_lib self-test: 134 checks, 0 failed`. The base-shape mutant above is the null control of the positive arm (it is red only on the three ids with a lower-case or dotted segment, and green on `R11-CARRY-PREDICT`); the permissive mutant is the null control of the negative arm. The corpus figure below reads 786 of 900 under the base shape, so the widened shape is what separates the two.

## Figures

- Dashed group ids in every `wave-*` roster under dev/programme/rosters/ and dev/archive/rosters/, then how many match `GROUP_NAME`, then how many match the base shape: 900, 900, 786. Command: `python3 -c 'import glob,json,re,sys; sys.path.insert(0,"tools/audit/seat"); import roster_lib as r; ids={g["group"] for p in glob.glob("dev/programme/rosters/wave-*.json")+glob.glob("dev/archive/rosters/wave-*.json") for g in json.load(open(p)).get("groups",[]) if "-" in g.get("group","")}; print(len(ids), sum(bool(re.fullmatch(r.GROUP_NAME,i)) for i in ids), sum(bool(re.fullmatch(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+",i)) for i in ids))'`.
- Readers of `GROUP_NAME` on main: none. Command: `git grep -c GROUP_NAME origin/main -- .` prints nothing, rc 1. Null control, the same rule at the head: `git grep -c GROUP_NAME 54b0cadd0db0527c7a013deaf8bf39f3a80a62a9 -- .` prints `tools/audit/seat/roster_lib.py:8` (the definition and the self-test arm), rc 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 1 script(s) run, 37 scoped out.`, scope.run `tests/entities.py`; run with `PYTHONPATH=tests/hastub`: `ALL 2865 ENTITY CHECKS PASSED`. The `run_always` lines of `tests/run.sh` (`env_drift.py --claims-only origin/main`, `closure.py selftest`, `layout.py`, `harness_headers.py`) each exit 0.

## Red checks

none

## Forward-carry

none

## Friction

none
