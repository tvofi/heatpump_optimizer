"""B6's test as the note writes it, on every kind of installation that can stand behind an on/off valve: does "proven" mean "opens by itself"?
An installation = where the timer sits, what the relay does when its power returns, which way the actuator rests, how the helper reads the relay, whether the state is reported or assumed.
Truth = the WATER: after Home Assistant stops while the valve was ordered shut, and after a power cut while it was ordered shut, does water flow within 2 h?
Orders are given as the product gives them: "open"/"shut" to the entity; the helper turns them into relay on/off."""
import itertools

TIMER = ("in the relay", "a rule in the hub or bridge", "an automation in Home Assistant", "none")
POWER = ("off", "on", "as before")                       # the relay when its power returns
REST = ("open without power", "shut without power")      # the actuator
HELPER = ("right way", "wrong way")                      # does the entity's "open" let water through
REPORT = ("reported", "assumed")                         # assumed: the entity shows the last order


class Plant:
    def __init__(s, timer, power, rest, helper, report):
        s.timer, s.power, s.rest, s.report = timer, power, rest, report
        s.open_is_on = (rest=="shut without power") if helper=="right way" else (rest=="open without power")   # which relay state the helper calls "open"
        s.relay = s.open_is_on; s.shown = True; s.ha = True; s.hub = True; s.by_ha = False

    def order(s, open_):
        s.relay = s.open_is_on if open_ else not s.open_is_on; s.shown = open_

    def wait2h(s):
        """The timer switches the relay OFF some minutes after it went on (auto_off, PulseTime, on_time); an automation does the same by an order."""
        if s.relay and (s.timer=="in the relay" or (s.timer=="a rule in the hub or bridge" and s.hub) or (s.timer=="an automation in Home Assistant" and s.ha and s.hub)):
            s.by_ha = s.timer=="an automation in Home Assistant"; s.relay = False
            if s.by_ha: s.shown = s.open_is_on is False

    def cut(s):
        before = s.relay; s.relay = {"off": False, "on": True, "as before": before}[s.power]

    def reads_open(s): return s.shown if s.report=="assumed" else s.relay==s.open_is_on
    def water(s): return s.relay if s.rest=="shut without power" else not s.relay


def truth(kind):
    a = Plant(*kind); a.order(False); a.ha = False; a.wait2h()                       # crash while ordered shut
    b = Plant(*kind); b.order(False); b.cut(); b.ha = False; b.wait2h()              # power cut while ordered shut, and Home Assistant does not come back
    c = Plant(*kind); c.order(True)                                                  # and in normal life: does "open" mean water
    d = Plant(*kind); d.order(False); d.ha = d.hub = False; d.wait2h()               # the radio or the hub dies while ordered shut
    return a.water(), b.water(), c.water(), d.water()


def test(kind, shut_first, void_calls, by_hand, asked=False, wait=False):
    """B6. shut_first: ordered shut again just before the power cut (the note does not say). void_calls: any order from Home Assistant in the window voids it. by_hand: the person feels the pipe (open: warm). wait: after the cut it again has 2 h to open."""
    p = Plant(*kind); p.order(False)
    if asked and kind[0]!="in the relay": return False                                 # the person says where the timer is set
    if p.reads_open(): return False                                                  # did not shut: no test
    p.wait2h()
    if not p.reads_open() or (void_calls and p.by_ha): return False
    if by_hand and not p.water(): return False
    if shut_first: p.order(False)
    p.cut()
    if wait: p.wait2h()
    return p.reads_open() and not (by_hand and not p.water())


if __name__=="__main__":
    kinds = list(itertools.product(TIMER, POWER, REST, HELPER, REPORT)); print(f"{len(kinds)} installations; 'proven' by the test, and of those how many do NOT let water through by themselves")
    for name, kw in (("the note, cut while it reads open", dict(shut_first=False, void_calls=False, by_hand=False)), ("the note, shut again before the cut", dict(shut_first=True, void_calls=False, by_hand=False)),
                     ("+ an order from Home Assistant voids it", dict(shut_first=True, void_calls=True, by_hand=False)), ("+ the person feels the pipe", dict(shut_first=True, void_calls=True, by_hand=True)), ("+ the person says the timer is set in the relay itself", dict(shut_first=True, void_calls=True, by_hand=True, asked=True)), ("+ after the cut it again has 2 h to open", dict(shut_first=True, void_calls=True, by_hand=True, asked=True, wait=True))):
        pr = [k for k in kinds if test(k, **kw)]; bad = [k for k in pr if not all(truth(k))]
        print(f"\n{name}: {len(pr)} proven, {len(bad)} of them falsely")
        for k in bad:
            a, b, c, d = truth(k); print("   ", "; ".join(k), "->", ", ".join(w for w, ok in (("no water after a crash", a), ("no water after a power cut", b), ("'open' is shut, always", c), ("no water once the radio or hub dies", d)) if not ok))
        n = [truth(k) for k in bad]; print(f"    the false ones: no water after Home Assistant stops {sum(not t[0] for t in n)}; of the others, 'open' is shut always {sum(t[0] and not t[2] for t in n)}; of the rest, no water once the radio or hub dies {sum(t[0] and t[2] and not t[3] for t in n)}")
        print("    truly proven:", ["; ".join(k) for k in pr if all(truth(k))])
