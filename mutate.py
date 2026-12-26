import sys

path, name = sys.argv[1:]
s = open(path).read()
at = s.index("def _combi_flux_exchange(")
head, body = s[:at], s[at:]
BREAK = "        if settled:\n            break\n"
SET = "        settled = np.allclose(plan, dhw_power, atol=1e-4)\n"
PLAN = "        plan = build(levels, space_net)\n"
NONE = "    space_net: Any = None\n"
EDITS = {
    "none": [],
    "never-stops-early": [(BREAK, "")],
    "stops-too-early": [(SET, SET.replace("1e-4", "0.5"))],
    "stops-one-round-late": [
        (BREAK, "        if settled and held:\n            break\n        held = settled\n"),
        (NONE, NONE + "    held = False\n")],
    "forgets-the-last-flux": [("        space_net = net_under(dhw_power, space_net)\n        plan = build",
                               "        space_net = net_under(dhw_power, None)\n        plan = build")],
    "takes-the-newest-plan": [("key=lambda taken: taken[0])", "key=lambda taken: 0)")],
    # From a solve's second exchange on, the flux the plan is built on swings, so the plan need not repeat.
    "later-exchanges-swing": [
        (NONE, NONE + "    _XJ[0] += 1\n    turn = 0\n"),
        (PLAN, "        turn += 1\n        space_net = space_net + (0.3 * (turn % 2) if _XJ[0] > 1 else 0.0)\n" + PLAN)],
}
for old, new in EDITS[name]:
    if old not in body:
        sys.exit("absent: " + repr(old))
    body = body.replace(old, new, 1)
open(path, "w").write(head + body + "\n\n_XJ = [0]\n")
