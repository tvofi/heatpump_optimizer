INCOMPLETE

# combi-stop-rule: first answer

Tree 8cf2c9488e. A closed loop: the tree's own solver and arbiter, a pump with its own supply thermostat, a two-layer store; 1-minute passes, one simulated day a cell, a solve each hour (the product solves more often). 32 houses: layered, uniform, tank in tank, separate; one zone and two; cold and mild; a day price with cheap hours and a flat one.

- **Most of what is written over 45 is not a hot store.** The set-point is the pump's outlet, which stands 6 to 8 K over the store at power. In the one-zone cold layered cell the loop writes up to 51 while the store stands at 43 to 44.
- **But there is a fault.** The loop writes the measured supply plus 1 K for each kW the draw is under the level, and never less than 0.3 K under that supply. A pump that draws more than planned therefore carries the target up with its own water. Uniform store, one zone, mild: planned 1.4 kW, drawn 2.9 kW, the plan lets the store cool to 30, the loop writes 53 to 55 and the store rises 6.5 K in the hour, to 47.
- The same is seen with separate tanks (two zones, mild): 60 minutes over 45 that the plan did not ask for. So it is no matter of the shared store.
- Where the plan charges the store, the write follows it, and the store maximum is the right limit.
- In test: a bound in the loop from the plan's own store track. A first form (planned store plus the plan's 5 K charging offset) is rejected: it holds the pump back in cold weather, the house with separate tanks too.

Still running: the second form, v11.3.5 on the same houses, and the migration (store maximum 45), a cold and a mild week.
