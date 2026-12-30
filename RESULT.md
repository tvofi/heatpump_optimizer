INCOMPLETE (first findings; full runs in progress)

# judge-brc-features-model: head 820242c65bb0, base a5b4956115a9

## Findings on the product so far

**P1. The tank of a house without a valve no longer cools.** `zone_physics.py:274` (`stood = buffer`) and the two scalar packers. Changed by 01c4a99ce8, whose message gives no reason; before it the line was `buffer - buffer_loss_kw(p, buffer) / buffer_capacity(p) * dt`, and the approved design (R12-ONE-ENGINE, section 3) says the idle tank cools.
Two zones without a valve, 45 C, 48 h, 1 kW: base 31.67 C, head 45.00 C, repaired 31.67 C. Rooms are unmoved.

**P2. The scalar step answers for the old house after a parameter is edited in place.** `zone_physics.py:770` compares the prepared plant's `params` with the model's, which are the same object. Loss 0.4 set on a model that has stepped: room 20.744 C, a fresh model 20.134 C; base 20.070 both ways. Whether the product edits in place is being measured.

product.diff holds both repairs (draft).
