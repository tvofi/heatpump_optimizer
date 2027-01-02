"""How half is counted: the one loop of B4 with the owner's two limits. Pure; a shape for `rooms.py`, not production code. Run: python3 count.py"""
import itertools
from dataclasses import dataclass


@dataclass(frozen=True)
class Room:
    """kind: 'unproven' and 'proven' (only open or shut), 'position', 'thermostat'. radiators: valves, a floor loop counts as one. warm: reading less ceiling, K."""
    name: str
    kind: str
    radiators: int = 1
    warm: float = 0.
    lower: bool = True                                           # the law (B2, B5, B8) wants it lowered
    answers: bool = True                                         # a silent valve told to lower counts as lowered and cannot be opened


def lowered(rooms, cold, need=0.):
    """The rooms that stay lowered. Opens the coolest, room by room, until no more than half of all known radiators are unproven and shut,
    no more than half of the rooms are lowered in very cold weather, and what stands open carries the pump's least flow. Half rounds down."""
    every = sum(r.radiators for r in rooms); part = lambda rs: sum(r.radiators for r in rs)
    # a room that alone holds more than half of them unproven can never shut; the others then need not open for it
    down = {r for r in rooms if r.kind != "thermostat" and r.lower and not (r.kind == "unproven" and 2 * r.radiators > every and r.answers)}
    while True:
        over = 2 * part(r for r in down if r.kind == "unproven") > every
        if not over and (not cold or 2 * len(down) <= len(rooms)) and part(r for r in rooms if r.kind != "thermostat" and r not in down) >= need * every: return down
        can = [r for r in down if r.answers and (r.kind == "unproven" or not over)]        # only a room whose opening helps
        if not can: return down
        down.discard(min(can, key=lambda r: r.warm))


def R(kind, n, radiators=1): return [Room(f"{kind[0]}{i + 1}", kind, radiators, 1. + i / 10) for i in range(n)]


CASES = (("4 rooms, unproven", R("unproven", 4)), ("5 rooms, unproven", R("unproven", 5)), ("1 room, 1 radiator, unproven", R("unproven", 1)), ("1 room, 2 radiators, unproven", R("unproven", 1, 2)),
         ("1 room, position", R("position", 1)), ("3 rooms, one with 2 radiators, unproven", [Room("big", "unproven", 2, 2.)] + R("unproven", 2)),
         ("slab of 5 loops and 3 radiators, unproven", [Room("slab", "unproven", 5, 2.)] + R("unproven", 3)), ("slab of 3 loops and 3 radiators, unproven", [Room("slab", "unproven", 3, 2.)] + R("unproven", 3)),
         ("2 proven, 2 unproven", R("proven", 2) + R("unproven", 2)), ("2 position, 3 unproven", R("position", 2) + R("unproven", 3)), ("3 thermostats, 2 unproven", R("thermostat", 3) + R("unproven", 2)), ("5 proven", R("proven", 5)))

if __name__ == "__main__":
    print(f"{'house; the law wants every bare room lowered':46s}{'stay lowered':>26s}{'in very cold weather':>26s}")
    for n, rs in CASES: print(f"{n:46s}" + "".join(f"{' '.join(sorted(r.name for r in lowered(rs, c))) or 'none':>26s}" for c in (False, True)))
    m = bad = 0
    for n in range(1, 6):                                        # every mix of up to five rooms, one or three radiators in the first
        for kinds in itertools.product(("unproven", "proven", "position", "thermostat"), repeat=n):
            for first, cold, mute, need in itertools.product((1, 3), (False, True), (False, True), (0., .4)):
                rs = [Room(str(i), k, first if i == 0 else 1, (7 * i % 5) / 2, answers=not (mute and i == 0)) for i, k in enumerate(kinds)]; d = lowered(rs, cold, need); m += 1
                part = lambda q: sum(r.radiators for r in q); can = [r for r in d if r.answers]
                # a limit is broken only where no valve that answers could mend it; a silent one that was told to lower counts as lowered
                bad += 2 * part(r for r in d if r.kind == "unproven") > part(rs) and any(r.kind == "unproven" for r in can)
                bad += bool(can) and ((cold and 2 * len(d) > n) or part(r for r in rs if r.kind != "thermostat" and r not in d) < need * part(rs)) and not 2 * part(r for r in d if r.kind == "unproven") > part(rs)
    print(f"{m} houses of up to five rooms: {bad} over a limit while a lowered room could still be opened")
