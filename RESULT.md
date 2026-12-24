# ciproxy actuation-step aed63bc0 r-stress

head=aed63bc06e272d0a8fffcc3aec160b4be97c8530
target=aed63bc06e272d0a8fffcc3aec160b4be97c8530
main=d38f3c78617cb8970231010a68a910e42bffddb5
tree=80393faa2d8108fbdfc0268457d467b62b5594c5
started=2026-12-24T10:23:21Z finished=2026-12-24T10:44:27Z

## Steps (planned, each with its rc or NOT RUN)
stress rc=1

## FAIL lines
87:  FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 16652 ms of CPU = 415x the 40.2 ms reference measured beside it (budget 387x)]
88-  ok   every scenario has a per-scenario budget on record
89-  winter_mild/1z/space re-solved 3x on the sweep's own ruler -- a fresh reference sample, then the trailing-median unit that sample updates, then the solve -- median 42.9x its reference (min 41.7x, max 49.3x), within its budget -- the sweep's single reading of 50.0x was runner variance, not a regression (#1947)
90-  winter/pv re-solved 3x on the sweep's own ruler -- a fresh reference sample, then the trailing-median unit that sample updates, then the solve -- median 130.5x its reference (min 129.7x, max 132.1x), within its budget -- the sweep's single reading of 141.6x was runner variance, not a regression (#1947)
91:  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 59.2x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 69.3x over 3 re-solves (min 59.9x, max 78.9x)]
92-  ok   no scenario got dramatically cheaper without a re-record
93-  kernel doubt band: re-solved 1 scenario(s) 3x on both trees in 5.0 s (a worktree of origin/main); winter/1z/space/pin-off median 74 ms against 72 ms
94-  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)

## Last 40 log lines
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 184.2 s of solver CPU against 2.5 s of reference CPU = 73.24x; same-host sweep CPU: 184.2 s vs baseline 167.8 s = 1.0977x over 54 scenario(s); factor is 1.414x (reference ratio 73.24x vs fallback 68.54x)
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.93x (352x x 1.1 wobble), sweep budget 0.94x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

2 of 136 STRESS CHECKS FAILED

VERDICT: PART-FAIL stress
