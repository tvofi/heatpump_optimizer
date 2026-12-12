Question: R11-DOCS-HEAT-CURVE-EVIDENCE's whole brief (carry 0) is already on main at the dispatched base edae5184; close the group with no pull request, or name what remains?

Refusing check: the brief's own "Re-measure at your merge base" (no command refused; there is no diff to make).

Measured at base edae518476f1ae787407ca818df01437cad956bb (an ancestor of origin/main), docs/heat-curve.md:

    $ git log -S"Bankaifan" --format='%h %ad %s' --date=short -- docs/heat-curve.md
    34246f6868 2026-12-06 R11-SEAM-docs: correct mechanism prose, menu position, identification basis, heat-curve evidence and generator comments to the code

- The stored-curve-parameter paragraph ("A stored curve parameter is rarely a parallel shift") at the base carries: the measurement credited to Bankaifan (firmware V3.92.3, LWDV 91-1/3, optimizer off, five E/F pairs within 0.1 K) marked *[measured]*; "T is the instantaneous outdoor temperature, not the controller's averaged one"; the control "27.12 °C against 27.1 °C read, where the averaged 6.5 °C would give 27.59 °C".
- The legend sentence ("Where the defaults come from") at the base reads "*[snippet only]* and, below, *[measured]* mark the evidence".
- The formula sentence no longer carries *[third party]*. The one remaining `third party` in the file (`git show edae5184:docs/heat-curve.md | grep -c "third party"` -> 1) is the Homey Luxtronik app citation under "Band, 3 K", a different fact, outside the carry.

Null control: at 34246f6868^ the same paragraph reads "checked against the targets that contributor's controller reported *[third party]*" and `grep -c Bankaifan` -> 0, so the check above reads the defect where it existed.

Figures re-derived from the paragraph's own formula F + (E - 20)(F - T)/(20 - (T - F)/2):
    python3 -c "f=lambda E,F,T: F+(E-20)*(F-T)/(20-(T-F)/2); print(round(f(30,22,8.25),2), round(f(30,22,6.5),2))"
    -> 27.12 27.59   (the doc states 27.12 and 27.59)
    F 22->23 at E=30, T=-10/6/15 -> 1.15 / 1.25 / 1.35 K   (the doc states the same)

No code, no handoff/ ref, no body pushed: an empty diff opens no pull request.
