R12-INSTR-D5-SEAT-CONTINGENT closes as not needed at `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`: under owner ruling R12-PREP-C5 (2026-12-20) and `ADR-R12-027`, no D5 seat exceeds `dev/audit/config/scopes.json` `D5.ledger.max_units` (`4500`). Neither `.claude/workflows/audit-find.js` nor `dev/audit/config/scopes.json` is modified, and no commit is pushed to `refs/heads/handoff/r12-instr-d5-seat-contingent`. The highest D5 seat is `D5-s7` (`tests/features.py`) at `4460` units (`40` units below `4500`), and `D5-s9` (`rest`) is `3815` units (`685` below `4500`); if later merges reach `tests/features.py` before `<BASE>` is pinned, `check_scopes.py --repo . --ref <candidate> --round 12` re-checks that headroom.

## Head

`a8912b46825f7ab650b45c172e1630d8f8c82538`

## Mutation proof

n/a: no code or config diff (`R12-INSTR-D5-SEAT-CONTINGENT` contingent trigger is false at `a8912b46825f7ab650b45c172e1630d8f8c82538`).

## Null control

Lowering `D5.ledger.max_units` to `4459` in a temporary copy of `dev/audit/config/scopes.json` (`<scratch>/scopes-4459.json`) makes `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --scopes <scratch>/scopes-4459.json` exit `1` and refuse `D5-s7` by name:

```text
FAIL D5 mode=cells seats=10 universe=1119 [s1:17f/0loc/0u, s2:620f/0loc/4286u, s3:64f/46861loc/3747u, s4:66f/69484loc/4241u, s5:88f/0loc/3583u, s6:115f/0loc/3847u, s7:1f/0loc/4460u, s8:34f/0loc/3889u, s9:68f/0loc/3815u, s10:63f/0loc/3713u]
   over ledger.max_units 4459: s7 holds 4460 units
```

## Figures

- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --round 12` (at `a8912b46825f7ab650b45c172e1630d8f8c82538`, exit `0`): `ref=a8912b46825f7ab650b45c172e1630d8f8c82538 seats=74`; `ok D5 mode=cells seats=10 universe=1119 [s1:17f/0loc/0u, s2:620f/0loc/4286u, s3:64f/46861loc/3747u, s4:66f/69484loc/4241u, s5:88f/0loc/3583u, s6:115f/0loc/3847u, s7:1f/0loc/4460u, s8:34f/0loc/3889u, s9:68f/0loc/3815u, s10:63f/0loc/3713u]`; `ok D6 mode=files seats=11 universe=430 [s1:13f/0loc/4013u, s2:70f/0loc/3806u, s3:1f/0loc/3260u, s4:1f/22150loc/3842u, s5:166f/0loc/3895u, s6:96f/67130loc/4094u, s7:43f/0loc/3947u, s8:2f/0loc/3903u, s9:2f/0loc/3456u, s10:1f/0loc/3253u, s11:35f/27065loc/4345u]`; `ok coverage tracked=22218 in_universe=2075 excluded=20143 unclassified=0`; `ok harness citations: 0 harness(es) implementing a brief's rule the brief does not cite`; `ok start evaluation round=12: 0 gap(s), 17 card(s) beside the finders`
- `python3 -I dev/audit/rounds/round12/finder-cut/glob_units.py --repo . --ref HEAD` (at `a8912b46825f7ab650b45c172e1630d8f8c82538`, exit `0`): D5 totals: `D5-s1=0`, `D5-s2=4286`, `D5-s3=3747`, `D5-s4=4241`, `D5-s5=3583`, `D5-s6=3847`, `D5-s7=4460` (`tests/features.py`, 1f, steps=M1+M2+M3+M4), `D5-s8=3889`, `D5-s9=3815` (`rest`, 68f, steps=M1+M2+M3+M4), `D5-s10=3713`; D6 totals: `D6-s1=4013`, `D6-s2=3806`, `D6-s3=3260`, `D6-s4=3842`, `D6-s5=3895`, `D6-s6=4094`, `D6-s7=3947`, `D6-s8=3903`, `D6-s9=3456`, `D6-s10=3253`, `D6-s11=4345`
- `python3 -I tools/audit/text_ledger.py units --dim D5 tests/features.py | wc -l` (at `a8912b46825f7ab650b45c172e1630d8f8c82538`, exit `0`): `4460`
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --scopes <scratch>/scopes-4459.json` (exit `1`): `over ledger.max_units 4459: s7 holds 4460 units`
- `git diff --stat b29766d502e072e96fafb72f09778f3cc04d7bbe..a8912b46825f7ab650b45c172e1630d8f8c82538 -- tests/features.py` (exit `0`): `1 file changed, 65 insertions(+), 66 deletions(-)` (D5-s7 moved from `4456` at dry run `b29766d502` to `4460`, headroom `40` under `4500`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
