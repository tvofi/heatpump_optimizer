`brief_lint.mjs` started one `git grep` over the whole tree per cited symbol (P884). It now reads the tracked text files once per run and answers every symbol from that read; a probe tree passed by directory is read again on each call. No issue is closed here.

## Head

0f51f23936bd5d9ccafdd516d6064daf71faf68e, base 112bd310b5b679d64438fc0fd9a51d33cde693bb.

## Mutation proof

The new acceptance `assertSymbolInTree` is silent when it holds, so the tool's output is unchanged.

- Old `symbolInTree` restored with the acceptance kept: exit 1, `SYMTREE VACUOUS: 'dot.ted' should be found` and `a tree changed between two calls was answered from the older read`.
- Read kept for every directory, not only the checkout: exit 1, the same two named checks.

## Null control

At the base the trial's search counter exits 1 (507 searches against a limit of 20) and prints the same output hash, 94311c409cdb47c2, as at the head.

## Figures

- 507 `git grep` calls at the base, 10 at the head, identical output hash: the trial harness's `greps 20` verb around `node tools/policy/brief_lint.mjs`.
- 214 symbols (127 found by `git grep -I -w -F`, 87 not) asked both ways with the same excluded paths: 0 disagreements, by a throwaway comparison script that is not committed.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
