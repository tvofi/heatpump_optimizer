"""short.py <tree>: the patched test's real --nightly path over houses 30, 72, 95, 113 and two curated ones (combi and cooling lanes were run in full in the sweep)."""
import os, sys
tree = os.path.abspath(sys.argv[1]); w = sys.argv[2]; os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree]
import setup_outcomes as S
from pathlib import Path
b = S.M.houses(); S.M.houses = lambda: {**b, "houses": [b["houses"][i] for i in (30, 72, 95, 113)]}
c = S.load_curated_fixtures(S.ROOT); S.load_curated_fixtures = lambda r=None: {**c, "houses": [h for h in c["houses"] if h["id"] in ("nv_dhw_tank_winter", "nv_room_source_b_instant")]}
S.check_combi_24h_lane = lambda **k: {"ok": True}; S.check_combi_cap_4942 = lambda *a: {"ok": True}; S.check_combi_step_size_4939_4941 = lambda: {"ok": True}
S.build_reach_artifact = lambda rows, re_, ch, cr: (print("reach rows", [(r["i"], len(r["funcs"])) for r in re_], [(r["id"], len(r["funcs"])) for r in cr]), {})[1]
if __name__ == "__main__": print("exit", S.main(["--nightly", "--workers", w, "--emit-reach", os.path.join(os.environ["HOME"], "run", "reach-" + os.path.basename(tree) + ".json")]))
