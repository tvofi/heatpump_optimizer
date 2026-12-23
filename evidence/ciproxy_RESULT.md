head=c8d0f60023de853937b3fe07c6da70c29bc6edd6
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=e350f305bd4757323efd11ae4854f29373d2d706
run.sh rc=1   MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 138 gated steps replayed (scope, launch, all gated, unread); failed: owner-only-launcher (rc 1 under concurrent load, rc 0 run alone); first replay mis-ordered launch before scope and is discarded
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
stress.py (inside run.sh, run alone with PYTHONPATH=tests/hastub): 1 of 133 STRESS CHECKS FAILED: "the sweep as a whole costs what it has always cost, relative to this machine" 69.49x over 68.54x budget

--- last 60 lines of run.log (nonzero run.sh rc) ---
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
       4s  python3 tests/closure.py selftest
    1603s  python3 tests/features.py
     939s  python3 tests/features_plan.py
      66s  python3 tests/features_surface.py
      38s  python3 tests/features_inputs.py
      32s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1277s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     261s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      40s  python3 tests/config_flow_steps.py
       5s  python3 tests/assistant.py
     187s  python3 tests/cycle_lane.py
      44s  python3 tests/structure.py
      29s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
      10s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     148s  python3 tests/finite_boundary.py
      80s  python3 tests/class_ratchet.py
       7s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     438s  python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
    1934s  python3 tests/arch_score.py
      78s  python3 tests/arch_score_head.py
      39s  python3 tests/validate.py
      69s  python3 tests/edge.py
     119s  python3 tests/backtest.py
     357s  python3 tests/boost_drift_replay.py
     368s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     271s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      10s  node tests/card_drift.mjs 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
     881s  python3 tests/stress.py
     187s  python3 tests/harness_headers.py
    5885s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

--- last 60 lines of selftests2/step-020-owner-only-launcher.log (nonzero selftests rc, loaded run) ---
ok   mutant killed: run stderr (by 'host null')
ok   mutant killed: probe file (by 'no probe.json')
ok   mutant killed: no identity named (by 'naming no identity directory')
ok   mutant killed: identity dir (by 'readable identity directory')
ok   mutant killed: identity by name (by 'readable by name')
ok   mutant killed: deploy key (by 'readable deploy key')
ok   mutant killed: absent owner path (by 'does not exist proves nothing')
ok   mutant killed: absent owner path, real (by 'owner paths that do not exist')
ok   mutant killed: unreported state (by 'whose state the host does not report')
ok   mutant killed: a listing is a read (by 'that lists, even empty')
ok   mutant killed: open path (by 'the account can open')
ok   mutant killed: denied is not open (by 'host null')
ok   mutant killed: identity env (by 'outside the root, absent or not empty')
ok   mutant killed: home (by 'home outside the private root')
ok   mutant killed: credential (by 'git credential for the origin host')
FAIL mutant killed: credential unanswered (by 'fails without saying it has no credential')
ok   mutant killed: credential said no (by 'saying it could read no username')
ok   mutant killed: credential any exit (by 'fails without saying it has no credential')
ok   mutant killed: home dir unlistable (by 'there and cannot be listed')
ok   mutant killed: agent (by 'agent socket')
ok   mutant killed: home keys (by 'under the home is refused')
ok   mutant killed: public key (by 'public key under the home')
ok   mutant killed: credential class (by 'every credential-named variable')
ok   mutant killed: messaging exempt dropped (by 'the CLI's local messaging token')
ok   mutant killed: messaging exempt as a prefix (by 'near misses')
ok   mutant killed: messaging exempt as a pattern (by 'near misses')
ok   mutant killed: messaging exempt by segment (by 'near misses')
ok   mutant killed: token var (by 'even when the record names it')
ok   mutant killed: model exempt (by 'probe null: the account the launcher builds')
ok   mutant killed: model by record (by 'exempt only by the launcher's record')
ok   mutant killed: record written (by 'probe.json holds the owner's paths')
ok   mutant killed: record passed (by 'launch null')
ok   mutant killed: auth word (by 'every credential-named variable')
ok   mutant killed: key ends a segment (by 'every credential-named variable')
ok   mutant killed: plural (by 'every credential-named variable')
ok   mutant killed: whole words stay whole (by 'runs on into a longer one')
ok   mutant killed: word ends a segment (by 'runs on into a longer one')
ok   mutant killed: segments (by 'every credential-named variable')
ok   mutant killed: any case (by 'every credential-named variable')
ok   mutant killed: push url (by 'HPO_PUSH_URL')
ok   mutant killed: cloud (by 'cloud session is refused (CCR_')
ok   mutant killed: shim first (by 'not the shim first on PATH')
ok   mutant killed: mode var (by 'HPO_OWNER_ONLY unset')
ok   mutant killed: gh login (by 'reports a login')
ok   mutant killed: gh unanswered (by 'cannot be run, or does not return')
ok   mutant killed: gh any exit (by 'answers exit 2 has not said')
ok   mutant killed: gh exit 1 unsaid (by 'answers exit 1 and silent')
ok   mutant killed: gh said under another exit (by 'answers exit 4 has not said')
ok   mutant killed: gh said on stdout (by 'on either stream')
ok   mutant killed: gh real exits (by 'passes only by saying it holds no login')
ok   mutant killed: shim not asked (by 'shim itself is never asked')
ok   mutant killed: inherit (by 'inherits nothing')
ok   mutant killed: model name (by 'is no model credential')
ok   mutant killed: first probe (by 'red probe starts neither')
FAIL mutant killed: second probe (by 'probe, mirror with the descriptor, probe again')
ok   mutant killed: mirror rc (by 'mirror that fails')
ok   mutant killed: manifest (by 'no corpus manifest')
ok   mutant killed: one of (by 'both or neither')
ok   mutant killed: umask (by 'owner-only, the shim is installed')
owner_only self-test: FAIL mutant credential unanswered; mutant second probe

--- last 60 lines of stress-fix.log (stress alone, the failing check) ---
  winter_extreme/1z/dhw              RSS peak   113.4 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   113.4 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   113.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   113.4 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   113.4 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   113.4 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   113.4 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   113.4 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39507 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 82.1 B/solve over 60 solves; 2146.0 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.6 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 130.0 s of solver CPU against 1.9 s of reference CPU = 69.49x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [130.0 s of solver CPU vs 1.9 s of reference CPU = 69.49x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.18x (352x x 1.1 wobble), sweep budget 0.99x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 133 STRESS CHECKS FAILED

TOKENS input_tokens=238 output_tokens=65965 cache_creation_input_tokens=203871 cache_read_input_tokens=6536692 turns=118
METER started=2026-12-23T07:36:48Z finished=2026-12-23T09:54:17Z wall_s=8249 logs_bytes=4201091 model=claude-haiku-5-5
