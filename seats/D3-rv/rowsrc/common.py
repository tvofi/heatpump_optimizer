SEAM = ("the finder's rule (tabulate.py --tsv | grep SURVIVED) lists its own baseline survivor table, a record and not a re-measure at main; "
        "it does enumerate the phenomenon (surviving single-line mutants) as a class, so it is accepted as the class rule, with mutant_run.py over the line as the per-seam check at main")
def attacks(killed_or_survived, gate_note, reach, sev_note):
    return [
     "contention: the verdict is a pass/fail count and the probe numbers are deterministic floats/labels, immune to load; gate wall provisional (load1 ~1.1) -- holds",
     "gate mode: run at main through GATE_SCOPE=full GOLDEN_MODE=drift (env_drift.py --all against main^1) -- the CI mode, not the 5-fixture default; " + gate_note,
     "grid artefact: not an aggregate; own V2 cases are listed one by one -- holds",
     "null control: mutant_run's automatic NULL SURVIVED on the full gate (rc=0), and both probes' null arms read 0 -- present and passing",
     "real HA vs stub: " + reach,
     "severity by consequence: " + sev_note]
