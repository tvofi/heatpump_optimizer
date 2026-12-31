# Leads: two things the first power loop did and main's does not
Group: R13-INTAKE-R12-RESIDUE (R12-SEAM-actuation-feedback-P2 is done; its open rows went there).
Carry: R13-INTAKE-R12-RESIDUE

The loop of c2802d6e95 was replaced on purpose by another law (#4972, 1397b4ebcb). Neither point is shown to be a fault.
1. After a hot-water leg. The old loop kept the start target while the water was still hot from the tank charge (`flow_anchor.settling`). Main's `_feedback` (pump_arbiter.py:909) does not ask. One pass on main, flow target, ceiling 45, draw 2 kW, supply still 52 C, open-loop target 37: it writes 45. At supply 35 it writes 35. How long that lasts and what it costs is not measured. Reproduce over a whole changeover first; close it with the number if the target follows the water down within a few passes.
2. Diagnostics. The old loop named why it was off (`feedback_off`: indoor set-point, option off, no power meter, controlled temperature unread). Main's `diagnostics_view` (pump_arbiter.py:2331) gives no reason. #4747 stays open for installs whose controlled temperature is not read; this line would show it in a bundle.
Source: tag `archive/handoff/r12-fix-actuation-feedback` (or the branch), c2802d6e95.
