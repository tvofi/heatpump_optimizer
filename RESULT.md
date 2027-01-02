INCOMPLETE

Review of 398e8a0072990a190b066073cb9b76f2d8335a6f, whole (no earlier review of it on origin). Blocking points so far:

- **b1. A false sentence in user text.** `docs/configuration.md:1108` says an entity "whose maximum it cannot read, or one above 70 °C (a generic number helper), keeps the planned level instead" under a boost. This branch's #5102 ends that: with a 2 kW step planned and an entity maximum of 100, a boost asked 40 °C on the base (the plan's own) and asks 55 °C here. Cure: say that it gets the set-point of full power, the heating flow ceiling.
  Carry: R13-TIMED-WISH
