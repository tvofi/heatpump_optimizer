INCOMPLETE

Head 729488a8b6c91804e7cd83cf39f4def17392c277, base 33fe6194ce6a. Settled so far; closed loops, mutants and entities.py still run.

- By the code: whatever the head takes for mixing, main takes too. The two differ only while the tank is less than 2 K over the planned curve and the outlet is not over that curve.
- The learner alone: a valve truly 8 K lower, with the tank standing at 39 C under a curve of 40 from the start, or after a restart, is never learnt at head (0 of 48 quarters; main 48 of 48). Once the tank has moved 2 K it is learnt.
- Right thermometer, mild house: every printed figure equal on both trees.
- doc_claims.py whole at this head: rc 0, 493 checks.
