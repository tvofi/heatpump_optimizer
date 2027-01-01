Design done: 1496c1257d6053d3be55393023a81e4d15cbf3ea

Group R13-SEAM-LEARN-EVIDENCE, size L, one pull request in six commits. Note: design.md on design/r13-learn-evidence; prototype, scripts and figures in spike/.
Base d162a52a6ae45f8774d5795d4018bd75d8fc53a0, plan e4dd4e526652eb91e5290cbb87befd3b7184daf6.

Measured, base against prototype:
- Hot-water charges the plan did not ask for, booked as space heat: 12.6 to 0 kWh.
- A window open 8 h moves the learned heat loss by +0.032, not +0.171. It also costs speed, see question 1.
- Defrost: 14 of 16 learner groups answered by where in the interval it sat; now none. Refusing more intervals halved the learning and made nothing more accurate, so they are learned from.
- Learned values that outlive a replaced sensor: 17 of 21 to 0. An update resets nothing.
- Eleven kinds of house learn from as many intervals as before, one with only an indoor sensor included. A mode reading that fails every second time halves it.

Not proved: a late heat counter still misreads a charge that was seen. The marks for a pump fault, offline, cooling and a stove were patched in a script, not in the prototype. The humidity age limit and the single give-way rule are designed, not measured. The plan matrix and golden suites were not run.
On the prototype the suites move four checks that state the old behaviour (model 2, inputs 1, surface 1); two more model checks needed a changed stub, and one call lost an argument. Architecture score of the prototype: dS -0.0298, before the removals the note lists.
Three harnesses named in the issues are on no ref found; the spike's scripts stand in. The texts of the resting-draw carry and the two live-bundle figures were not found, so neither is designed.

Questions only the owner can answer:
1. May a house that has already learned its heat loss follow a real change more slowly? After a 30 % change it needs 3 to 5 days, not about 2, to come within 5 %. In return an evening with a window open no longer distorts it by 17 %. Recommended: yes.
2. When a power or heat meter is replaced, may the learned pump efficiency start again? It was fitted on the old meter. Recommended: yes.
3. A sensor that is moved or recalibrated keeps its name, so the program cannot notice. Is a line in the guide that points to the reset buttons enough? Recommended: yes.
