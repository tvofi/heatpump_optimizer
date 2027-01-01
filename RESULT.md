INCOMPLETE

Delta review, round 2, of 0d53f2b9b1392e5b18a20da24684af9db5af6401 against ba491cec00a9198dcaf08e053ddea48e93f0c973. Settled so far:

- Product code: no line differs; the whole `custom_components/` tree equals main 4989674191b5 plus the reviewed patch.
- Finder's harness (sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992): 365 of 1410 wrong minutes at the base, 0 at the head, null 0 at both.
- `tests/features_surface.py`: 1479 of 1479 at the head; the watchdog's notice removed: 1 red, the notice's own check.
- `tests/features_actuation.py`: 765 of 765 at the head; the three readers reverted: 1 red, the #5209 check.
- Running: the scoped gate, `tests/entities.py`, single mutants.
