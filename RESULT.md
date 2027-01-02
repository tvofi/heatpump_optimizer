INCOMPLETE - measurements still running; the cause and the direction below stand

# R13-WHAT-IF-DAY-WARMTH: does one degree more by day move the house?

Trial of 2 January for whoever designs or builds the slider. Throwaway code; nothing here is production code.

Heads stood on: objective `63118c3f11` (design/r13-seam-objective-wip, on `7d8f81fc2e`, main `4989674191`), thermostat `112e855c47`
(design/r13-thermostat-wip), what-if page `7c68308c94` (design/r13-what-if-page), plan `e4dd4e526`.

## The answer so far

1. **The plan's premise does not hold.** The new objective and the thermostat do not make the day temperature move the house. None of the
   objective prototype's arms touches the pull to the target, and the thermostat's law applies to a wish, not to the stored day temperature.
2. **The cause is one line.** The pull is `((room - target) / (target - lowest))^2`. Raising the target also widens what it is divided by, so
   for a room in the lower half of its band the pull gets weaker when more warmth is asked. By the product's own `comfort_terms`, 0.1 K more at
   19.5 °C is worth 0.87 SEK a day with the day temperature at 21 and 0.65 SEK at 22. It turns at about 20.2 °C.
3. **Smallest change:** count that band from the shipped day temperature, not from the one being tried. It belongs in R13-SEAM-OBJECTIVE, which
   already owes a new pull (#4451), so that plans move once.

Numbers per house follow when the runs end.
