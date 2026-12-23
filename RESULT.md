batch=1e65077b5379b26c579b1ccf117b8858494dfbc4
tree=f90118f6599bc61be88bdcd2069904715bcac241
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=d
run.sh HPO_FAST_SHARD=4/4 rc=0 seconds=1298
  MODE: SCOPED -- 41 script(s) run, 3 scoped out.
  SHARD: 4/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
env_drift --install-merge-driver rc=0 seconds=1 (MERGE-CLAIM: already-installed)
import numpy,homeassistant (PYTHONPATH=tests/hastub) rc=0 seconds=1
VERDICT: PASS

Part d ran 17 scripts in shard 4/4 with 3 lanes, all ok; run.sh ended with "17 TEST SCRIPT(S) PASSED; 3 SCOPED OUT AND NOT RUN" and rc=0. The 3 scoped-out scripts (arch_score.py, ha_contract.py, layout.py) belong to the gate's own closure plan, not this shard.

Class ratchet, quoted from the log: ok   N-swallowed-failure: seams_not_carried_not_narrow_parse=54 at its recorded 54

Not run here (not part d): stress.py, the batch-wide env_drift --claims-only check and entities.py (part a), instrument self-tests (part e), closures (part f). No second run, harness-time bound or script re-run was needed, since no script failed.

Log size (run.sh log): 593990 bytes.

TOKENS input_tokens=124 output_tokens=22695 cache_creation_input_tokens=156307 cache_read_input_tokens=3735138 turns=62
METER started=2026-12-23T13:11:31Z finished=2026-12-23T13:38:10Z wall_s=1599 logs_bytes=593990 model=withheld-per-policy
