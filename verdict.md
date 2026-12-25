Fix review: merge 4ef07bc958a7ba04263c2c834a5eb344f9a1d7fd
pending-ci: gate

Scope: the round `7cce02cd93..4ef07bc958` (one commit, fast-forward, `dev/programme/RULINGS.md` only) and the whole branch against main three-dot. Merges cleanly with `origin/main`.

## The order, item by item

| Item | Found |
|---|---|
| A | The quote "1. Yes. ... the list first." is unchanged. The seven readings now match questions 1 to 7 as ordered. The Cursor removal is gone from (6). |
| B | The reading "nothing of the assistant is built ..." is dropped, one of the two ways the order allows. The quote above it is unchanged. |
| C | One line under the entry, and the ruling it names ("the first 2") is in the section below. |
| D | Entry under `R12-OWNER-NIGHT-MINIMUM`, exactly the shortened text. Nothing of the elided words is added. |
| E | Quote exact; the reading under it as ordered. |
| F | Quote exact. |
| G | Quote exact, marked as the renewed night order. |

The quotes of D to G and the seven answers were compared by script with line breaks folded. Every changed line of the round belongs to one of the items; nothing else moved.

No line of the round states an opinion of a person: they are orders and readings of orders. No home path, account name or house detail is in the round.

## Outside records

`tools/ci/selftest_closures.json` is in the branch from e4315bc1d8, before this round, and is unchanged in it. See 1.

## Findings, all notes

1. Note: unverified: the self-test table could not be verified here. `selftest_absorb.py verify` at e4315bc1d8 answers VERIFY-REFUSED, because the artifact of run 51838421852 is unreadable from this box, as it was for the author. A seat that can read the artifact owes that check before the merge.
   Carry: #4898
2. Note: stale-body: the body's Head section names 7cce02cd93, not 4ef07bc958. It quotes no line this round changed.
   Carry: #4898
3. Note: account-name: an entry from before this round quotes tvofi verbatim with an outside contributor's public GitHub name. The same name is already credited in main (release notes, code comments), and the order keeps quotes byte for byte.
   Carry: dismissed: public credit already in main

CI's gate and the red history were not read here.

RESULT head=4ef07bc958a7ba04263c2c834a5eb344f9a1d7fd verdict=merge notes=3
