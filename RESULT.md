# RESULT: batchb-2731b30f-b2

head=2731b30fa2cfa257534b17c7ff5612a196b32486
target=2731b30fa2cfa257534b17c7ff5612a196b32486
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
tree=2a3bf6477890d7fc7b6e612610f85c68679e2cfe

class_ratchet rc=0 (95 s, logs/000.log)
features_plan rc=0 (1014 s, logs/001.log)
physics_metamorphic rc=0 (8 s, logs/002.log)
guard_pins rc=0 (14 s, logs/003.log)
doc_claims rc=0 (405 s, logs/004.log)
typing_ruler_mypy rc=1 (0 s, logs/005.log)
optimality: NOT RUN to its end yet: running for 3 min, last line: ok   DHW no-batch control (two_zone=False): every DHW step inside the model's own power bounds
finite_boundary: NOT RUN

    FAIL mypy is pinned at 2.4.1  [found nothing]
    FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
    ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==MISSING, threadpoolctl==3.8.0, voluptuous==0.16.0]
    FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
    ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==MISSING, threadpoolctl==3.8.0, voluptuous==0.16.0]
    FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    
    FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    
    REFUSING to measure. A count from an unpinned tool is not the
    census (#504). Install exactly what --print-requirements names.
    the last lines:
    | 
    | === typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   interpreter is at least Python 3.14.2
    |   FAIL mypy is pinned at 2.4.1  [found nothing]
    |   FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
    |   ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==MISSING, threadpoolctl==3.8.0, voluptuous==0.16.0]
    |   FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    | 
    | REFUSING to measure. A count from an unpinned tool is not the
    | census (#504). Install exactly what --print-requirements names.
    | 
    | 3 of 5 typing-ruler checks FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: typing_ruler_mypy rc=1: FAIL mypy is pinned at 2.4.1  [found nothing]
VERDICT: INCOMPLETE
