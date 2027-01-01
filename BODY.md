A Tibber account whose first home has no current subscription never set up, though another home had prices (D12-s2-03).

Rule: the first home if it has a subscription, as before; otherwise the only home that has one; if several others have one, none is chosen and the setup names their positions in Tibber's answer, with no name or address. A null home or container no longer raises.

Closes #5188

Cause: `prices_from_tibber_payload` read `homes[0]` only and answered an empty series when it had no subscription.
Process state: (b) no check had an answer with more than one home.
Since: v1.0.0.
Cost test: parser only; one pass over the account's homes per fetch.

Release note: A Tibber account whose first home has no subscription now uses the home that has one.

## Head

156367a436ca8655c59cc10465909b1976879319

## Mutation proof

On the base, the new checks of `tests/features.py` (#5188) raise `AttributeError: 'NoneType' object has no attribute 'get'`; the finder's harness reads `homes_subscribed_second_planned=0` on the base and 1 here. Mutation table: running.

## Null control

The base parser and this one over 399 answers of one to three homes: 254 identical. No answer whose first home has a subscription differs. The others moved only where the first home is null or without a subscription. The finder's harness: every other row is the same at both ends.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
