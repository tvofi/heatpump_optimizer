"""Reviewer's harness: one full setup per store whose document root is a list; WARNINGs naming it, taken at Logger.callHandlers.
RESULT list_root.warned=<stores warned>/<stores>; the healthy arm must read 0. Args: <docs.json> <k> <n> (shard)."""
import sys, json, asyncio, logging
sys.argv = [sys.argv[0], "none", *sys.argv[1:]]
SEEN = []
real = logging.Logger.callHandlers
def spy(self, r):
    if r.levelno >= 30: SEEN.append((r.name, r.getMessage()))
    return real(self, r)
logging.Logger.callHandlers = spy
src = open(__file__.replace("list_root_warn", "lifecycle")).read().split("cmd = sys.argv[1]")[0]
exec(compile(src, "lifecycle", "exec"))
print("STATE disable", logging.root.manager.disable, "level", logging.getLogger("heatpump_optimizer").getEffectiveLevel(),
      "store logger disabled", s._LOGGER.disabled, "level", s._LOGGER.getEffectiveLevel())
logging.disable(0); logging.getLogger("heatpump_optimizer").setLevel(20)
d, v = json.load(open(sys.argv[2])); k0, n = int(sys.argv[3]), int(sys.argv[4])
asyncio.run(boot(d, v, 1)); print("RESULT healthy.warned", sum("not a mapping" in m for _, m in SEEN))
hit = {}
for k in list(d)[k0::n]:
    SEEN.clear(); asyncio.run(boot({**d, k: "[1]"}, v, 1)); hit[k] = sum("not a mapping" in m for _, m in SEEN)
print("RESULT list_root.warned", sum(x > 0 for x in hit.values()), "of", len(hit), {k: x for k, x in hit.items() if x != 1})
