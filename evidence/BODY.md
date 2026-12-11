_Requested by **tvofi**_

The mechanical record beat (R9-FR-10): delivery rows for the merges that landed without one, generated from REST API facts by `tools/audit/seat/row` automation and written behind a guarded write set. Rows for merged pull requests #4130 (`a5dbe3d`), #4139 (`b45096d`), #4141 (`65fda71`), #4164 (`eb3ee67`), #4192 (`8200b9e`), #4208 (`00464f7`), #4211 (`b14d6c1`), #4212 (`513331e`), #4216 (`3fe682e`), #4221 (`faedc1c`), #4227 (`b355573`), #4229 (`c2661b8`), #4230 (`41b8feb`), #4232 (`d1adf2a`), #4233 (`187d6b2`), #4236 (`fdb191b`). This pull request disposes itself as record-class (only row files change); a row whose subject no roster group claimed carries the neutral phrasing. The handover's updated-for line stays manual by design.

## Head

`d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4` (the row commit this pull request opens at, computed against main at `13ff565`; a main that moved under the push is re-derived by the fetch/reset loop, never merged or forced)

## Figures

- delivery-status ledger at this head: `python3 tests/delivery_status.py` -- the instrument; re-derive at the head.
- each row file is exactly one line anchoring its own pull request number, never a table row: read back through the same anchor `policy_lint --record` applies.

## Mutation proof

n/a: record-only diff -- every file in this pull request is a `dev/programme/delivery/<N>.md` row file; there is no production, test or check code here to mutate.

## Null control

n/a: no quantified production claim; the one figure names its instrument and re-derives at the head.

## Red checks

`governance / record` (`record`), `tests / nightly-status` (`nightly-status`) and `governance / delivery-status` (`delivery-status`) may stand red on main at the base this beat was computed against; each is answered here.

- `governance / record` (`record`): a rowless merge is the batch interval the record protocol promises, and this pull request is that batch, which is the answer the check's own refusal text names. No cheaper detector exists than the check that already fired; its standing cost is one beat per batch.
- `tests / nightly-status` (`nightly-status`) and `governance / delivery-status` (`delivery-status`) grade `main`, not this pull request. This beat's delivery rows are precisely the drain `delivery-status` batches, so the red is the batch this beat exists to close; `nightly-status` executes nothing this diff changes and is answered because the shared reporter-input rule counts a row the diff rewrites. No cheaper detector exists than the check that already fired; its standing cost is one beat per batch.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] Written by this repository's own record automation under the three points of the contributing guide's licence section.
Third-party: none

## Approval

Opened by the hpo-author App. No review seat: where `record_row.py --automerge-check` passes at the head, the approver App approves and the beat merges it at that head once its required checks pass (tvofi, 2026-10-07); where it refuses, the review stays manual. The HANDOVER updated-for line stays manual; this automation never writes it.

