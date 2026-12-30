INCOMPLETE: joined and pushed; whole runs and the drift check still going

## For the seat of the frozen batch, now

`valve_store._settled_groups` leaves out the radiators' bend (`DrawingCircuit.bend`). With learned emitter evidence the "steady" house it returns is about 0.5 K too warm above and 0.3 K below, and the plant's own step moves away from it (-0.06 K/h); the deleted `_settled_two_zone` stood still. It is in 948da55b12 alone too, so the join left it. `settled-bend.patch` here repairs it with a pin; it gives the old figures again. `repro/settled_bend.py` shows both.
