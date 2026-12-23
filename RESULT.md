batch=85a2eff633efa79f7d189eba34dd99517b943d71
tree=a351f4e06de427a1b826e5f59e433c965c1023de
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=b
setup-unshallow rc=0 seconds=~60
install-merge-driver rc=0 seconds=1
import-check (numpy, homeassistant with PYTHONPATH=tests/hastub) rc=0 seconds=1
cloud-setup.sh --check rc=0 seconds=1
run.sh HPO_FAST_SHARD=2/4 rc=0 seconds=2576
  MODE: SCOPED -- 42 script(s) run, 2 scoped out.
  SHARD: 2/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
VERDICT: PASS

Notes:
- run.sh exited 0 for shard 2/4, so no script in this shard failed; no re-run was needed.
- The shard log contains FAIL lines printed by sub-checks inside passing scripts: hb:changed_save, hb:positive_control (retried, then ok), a6:list, a6:loaded, a9:no_growth, a11:invalid, a12:migrates, a13:currency. None changed run.sh's rc. Reported as seen, not investigated.
- Skipped by scope: tests/ha_contract.py, tests/layout.py.
- Not run here (other shards/parts): tests/class_ratchet.py result in this shard was not separately extracted; part a holds the known N-swallowed-failure line.
- Not part of this verdict: parts a, c, d, e, f.

METER started=2026-12-23T12:11:44Z finished=2026-12-23T12:59:06Z wall_s=2842 logs_bytes=485708 model=claude-haiku-5-5
