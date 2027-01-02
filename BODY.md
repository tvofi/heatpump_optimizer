Boost, block and Away each kept their own idea of when they end, whether they act and what they owe. They are now rows of one record, `custom_components/heatpump_optimizer/wishes.py`, with one door that ends them, one timer, one reader and one answer to what runs. R13-PAUSE, R13-THERMOSTAT and R13-HOT-WATER-WISH add a row each; none is built here.

Design: `design/r13-timed-wish` at 1bbc86ef015c, approved in `probe/pre-t-review-design-r13-timed-wish-2`. Its second part (#5167, Away in the record) is in this pull request too, as its verdict measured the two together.

Closes #5100
Closes #5102
Closes #5109
Closes #5110
Closes #5124
Closes #5167
Closes #5277

## What changes for a house

- Away lowers the house with Comfort or Boost selected too: an empty house is planned as Auto plans it, and the selected mode is back when somebody is. This also holds where a presence sensor says nobody is home and nobody pressed anything (#5167).
- A boost ends on its minute, with the plan in hand, and not at the next cycle (#5100).
- A boost pressed in Off stays pressed, writes nothing and says what it waits for in `boost_waits`; the same while the pump's own mode does not make that heat (#5109, #5124). A block says it in `block_waits`.
- Two boosts share what the pump can draw, hot water first, and `power_normalized` says the share given (#5277).
- A space block ends at each heated zone's own floor; a hot-water block is lifted for a cold tank only where a thermometer reads the tank (#5110).
- A boost sends the full-power target also where the flow entity's maximum is above 70 °C (#5102).
- An Away that ends, or Comfort, Boost or Auto chosen, while no price can be had: the plan made for what is over is dropped at that cycle and the pump gets its own settings back. A reload in that state is set up at once.
- With nothing pressed and nobody away, nothing moves but two stored documents: the Away file gets a mark, and the boost file is written once.

Going back to v12.0.0: boosts and blocks are kept, Away is off there; what v12.0.0 then writes is the newer word on the way forward.

## Head

HEADSHA, with `origin/main` at MAINSHA. Base of every comparison: that main joined with `handoff-wip/r13-batch-0` (bff2f8ad279b), `handoff-wip/r13-late-heat-2` (9bea1fd6b569) and `handoff-wip/r13-frost-release` (7d2fcb01bc06), which this branch has merged in.

MORE
