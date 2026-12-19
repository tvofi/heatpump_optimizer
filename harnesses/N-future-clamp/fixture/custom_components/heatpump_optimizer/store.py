from datetime import datetime, timedelta
from typing import NamedTuple
class Domain(NamedTuple):
    kind: str
    ahead_h: float = 0.0
DOMAINS = {"hold": {"until": Domain("instant"), "last_seen": Domain("instant")}}
def _tries():
    return {n: {k: {"": d} for k, d in t.items()} for n, t in DOMAINS.items()}
def store_name(key):
    names = [n for n in DOMAINS if key.endswith("_" + n)]
    return max(names, key=len) if names else None
def _bound_instants(value, bound, where, zone, hits, path, node):
    if isinstance(value, str):
        when = datetime.fromisoformat(value)
        if when > bound + timedelta(hours=getattr(node.get(""), "ahead_h", 0.0)):
            hits.append("/".join(map(str, path)))
            return bound.isoformat()
        return value
    if isinstance(value, dict):
        return {k: _bound_instants(v, bound, where, zone, hits, path + (k,), node.get(k, {})) for k, v in value.items()}
    return value
class QuarantiningStore:
    def __init__(self, hass, version, key, lead=timedelta(0)):
        pass
