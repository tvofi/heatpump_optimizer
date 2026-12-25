VERDICT: INCOMPLETE
head=d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7
target=ciproxy/batchd1-d0608f6a-heavy
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=5e113dd9801d3e33656f6b8a70be9ce15b9380e0
--- scripts (name rc seconds) ---
doc_claims rc=0 seconds=385
class_ratchet rc=0 seconds=102
harness_headers rc=1 seconds=243
structure rc=0 seconds=209
cycle_lane rc=0 seconds=169
stress rc=1 seconds=924
backtest rc=0 seconds=90
boost_drift_replay rc=0 seconds=276
optimality rc=0 seconds=251
edge rc=0 seconds=49
arch_score_head rc=0 seconds=124
finite_boundary NOT RUN
--- FAIL lines (with 3 lines after; logs as '    | ' ) ---
--- last 40 lines of each non-zero script ---
harness_headers:
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=10.2s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   ok   the executed harnesses leave their committed output byte-identical
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 1 of 119 HARNESS HEADER CHECKS FAILED
stress:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 123.9 s of solver CPU against 1.6 s of reference CPU = 79.73x; same-host sweep CPU: 123.9 s vs baseline 117.5 s = 1.0545x over 54 scenario(s); factor is 1.414x (reference ratio 79.73x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.14x (352x x 1.1 wobble), sweep budget 0.86x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 2 of 136 STRESS CHECKS FAILED
VERDICT: INCOMPLETE
