COMPLETE: four repairs pushed on the joined tree; two reds remain there that are the same without them

Head: ea0fd7eab62298ae1a2111f9f9b809bbf31e7f69 on refs/heads/handoff-wip/r12-brc-speed-notes, four commits on
da370ea4b4 (refs/heads/handoff-wip/r12-cloud-brc-ckpt2-joined, per the orchestrator's note). All four applied without conflict.
x86_64, 4 cores; OpenBLAS kernels named per run. No pull request.

## The commits

| # | commit | what | red before | green after |
|---|---|---|---|---|
| 1 | bd3b49320d | finding 3: tests/features_model.py walks one model (no valve, and behind a manual valve) through changed inputs against a fresh one | on cef71798ff production code: `long horizon` (broadcast error), defrost table and gains list in place, emitter-factor step still stale | with commit 2 |
| 2 | 7d848033a9 | finding 2: both memories hold a deep copy; the COP key also holds the horizon length | - | features_model ALL 1187 passed |
| 3 | 72f2cb40eb | finding 5: limits 0.1448, 0.0042, 0.0175 (one summer_negative, one shoulder winter_cold, dhw one summer_negative); cells stay claimed | each limit set one step under its figure: 3 of 116 checks failed, those three cells | the three cells pass on Haswell and SkylakeX |
| 4 | ea0fd7eab6 | finding 4: dhw two winter_moderate winter_cold 0.026 to 0.004; alone, last; needs da370ea4b4 before it | not run red: the unrepaired tree measures 2.34 / 2.55 %, above 0.4 % | joined tree: 0.0000 % Haswell, 0.2551 % SkylakeX |

Each input dropped from either key in turn turns the check of commit 1 red, 17 of 17, run on the joined tree:
COP key outdoor, humidity, length, parameters, its deep copy; horizon key n, dt, outdoor, sun, wind, precipitation,
free heat, room heat, clock; prepared plant deep copy, parameters, emitter factor.

## Found on the way, not in the review

The COP memory's key had no horizon length: a horizon of one length, then another over the same weather arrays, raised a
broadcast error. Commit 2 cures it. I did not trace whether the product asks for that.
Carry: R12-ONE-ENGINE

Commit 3 changes how the claimed cells are checked: every cell is now held to its bar, and "a claim is not stale" compares
with the 0.1 % default rather than the cell's bar (otherwise a claimed cell at its limit would read stale).
Carry: R12-ONE-ENGINE

No money form of a bar exists in tests/optimality.py, so the two small-money cells have percentage limits.
Carry: dismissed: file lacks money form

## Same plans, and time

- 25 random houses (review's walks.py and rh.py), measured on cef71798ff plus commits 1 and 2 before the join:
  no line differs from the speed commit's parent f24cf262ab. Against cef71798ff, 5 houses differ, only at steps after an
  in-place edit, where cef71798ff differs from a fresh model (5 gains, 3 defrost) and the cured tree does not.
- Four solves, best of four, CPU seconds, Haswell, da370ea4b4 against head, five alternating runs; plans and objectives identical:

| case | before | after |
|---|---|---|
| one zone | 0.225, 0.245, 0.224, 0.233, 0.231 | 0.245, 0.268, 0.263, 0.238, 0.223 |
| two zones | 1.336, 1.309, 1.355, 1.420, 1.288 | 1.398, 1.416, 1.463, 1.322, 1.272 |
| one zone, hot water | 0.364, 0.411, 0.398, 0.366, 0.398 | 0.401, 0.411, 0.397, 0.380, 0.394 |

  The ranges overlap; in the two runs where the cured tree ran second it was slower, in the swapped runs not consistently.

## Last line and rc on the head

| check | rc | last line |
|---|---|---|
| tests/physics_metamorphic.py (Haswell) | 0 | ALL 38 PHYSICS METAMORPHIC ORACLES PASSED |
| tests/features_model.py (Haswell) | 0 | ALL 1187 FEATURE CHECKS (MODEL SEAM) PASSED |
| tests/optimality.py (Haswell, SkylakeX) | 1, 1 | 1 of 116 OPTIMALITY CHECKS FAILED |
| tests/structure.py | 1 | 2 budgets breached |

**Red 1, not from these commits.** optimality: `dhw|one|winter_narrow|shoulder` 0.147 % over its 0.1 % bar, the same on
da370ea4b4 alone (Haswell run). It is the review's finding 1; this job was told not to touch that bar.
Carry: R12-OWNER-COMBI-LAYERED

**Red 2, not from these commits.** structure: class_excess_loc 14016 > 14013 and module_excess_loc 16702 > 16693,
identical on da370ea4b4 alone. On cef71798ff, commits 1 and 2 passed the ratchet (one line paid in `_nzone_pump_heat`).
No budget file touched.
Carry: R12-ONE-ENGINE

Not run: ruff (absent here), the rest of the suite, mutation table, golden drift, the red-history read.
