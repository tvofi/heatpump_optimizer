

# --- measurement: three wordings of one check, on the same runs ---
import json as _j, os as _o


def _lens(ps):
    return [len(p) - 1 for p in ps]


def _with(cap, moving=False):
    _optmod._XJ = [0]
    _optmod._COMBI_EXCHANGE_ROUNDS = cap
    obj = []
    try:
        plans, miss = _cg_rounds(lambda: obj.append(float(_ct_solve()[1].objective_value)), moving)
    finally:
        _optmod._COMBI_EXCHANGE_ROUNDS = _cg_round_cap
    return plans, miss, obj


_a16, _m16, _o16 = _with(16)
_a8, _m8, _o8 = _with(8)
_mv = _with(_cg_round_cap, True)[0]
_own = _with(_cg_round_cap)[2][0]
_four = _cg_round_cap == 4 and bool(_mv) and all(n == 4 for n in _lens(_mv))
_exact = all(len(p) - 1 == (_cg_settled(p) or 16) for p in _a16)
_first = bool(_a16) and 0 < _cg_settled(_a16[0]) < 16
_parts = {
    "a moving one is published after four builds": _four,
    "every exchange ends at its first repeat or at 16": _exact,
    "the first exchange settles before 16": _first,
    "some exchange goes past 4": max(_lens(_a16)) > 4,
    "some exchange reaches 16": any(n == 16 for n in _lens(_a16)),
    "rounds past the fourth miss no less hot water": all(min(m[:5]) <= min(m) + 1e-9 for m in _m16 if len(m)),
    "cap 16 ships no plan that ranks lower": _own <= _o16[0] + 1e-6 * abs(_o16[0]),
    "every exchange ends before a cap of 8": bool(_a8) and all(0 < n < 8 for n in _lens(_a8)),
}
_texts = {
    "main": _four and _parts["every exchange ends before a cap of 8"],
    "middle": _four and _exact and _first and _parts["some exchange reaches 16"] and _parts["rounds past the fourth miss no less hot water"],
    "new": _four and _exact and _first and _parts["some exchange goes past 4"] and _parts["cap 16 ships no plan that ranks lower"],
}
print("ROW " + _j.dumps({"mutant": _o.environ["MUT"], "texts": _texts, "parts": _parts,
                         "len16": [(len(p) - 1, _cg_settled(p)) for p in _a16], "len8": _lens(_a8),
                         "moving": _lens(_mv), "own": _own, "at16": _o16}, default=bool))
