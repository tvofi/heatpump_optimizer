<!-- `pr-contract` requires every heading below; each but the licence is content
or an explicit `n/a: <reason>`. Run `tools/pr/prepr.sh <this body>` first. -->

Why this change, and what it measures.

## Head

The SHA you measured everything below at.

## Mutation proof

Break the fix and paste the checks that go red. Naming none proves nothing.

## Null control

What the unmodified tree does.

## Figures

`none`, or one line per figure with the command that printed it; name the
instrument, not what it prints. `pr-contract` refuses a command that does not
resolve, never re-runs one, and renders the registered figures: the body stores
no figure block. Gate rise: explain under `## Architecture score`.

## Red checks

`none`, or each failing check and each open `code-scanning alert <n> (<rule id>)`
that `pr-contract` lists, by name, with the answer the root-cause rule requires:
the cheaper detector and its standing cost, or the finding that none exists.

## Forward-carry

`none`, or per finding the path it lands in and `Carry: <dest>`.

## Friction

`none`, or one line per event: `<rule_id>: <unclear|contradiction|unenforced|stale|cost>: <evidence> Carry: <dest>`.

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`, or each included work and its licence.
