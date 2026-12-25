A well-formed entry followed by a BULLET that carries no label. The first line
opens an entry and parses; the second starts with a list marker, so it is a
second event and not a wrapped continuation of the first -- and it names no
rule and no class. Before this fixture existed the parser folded any line that
was not `id: event:`-shaped into the entry above it, marker or not, so this
bullet was accepted as evidence text -- and the histogram, keying on the first
backticked span, filed it under `fixer.md`: refused nowhere, and counted
against a rule it never named.

## Head

`0000000000000000000000000000000000000000`

## Mutation proof

Reverting the guard turns the ratchet red.

## Null control

Clean.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

- `ratchet-budgets`: `cost`: a one-sided cap is measured at head only, so two branches
  can each be honest and their merge red.
- a second bullet with no label after a labelled one, naming `fixer.md` in passing

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
