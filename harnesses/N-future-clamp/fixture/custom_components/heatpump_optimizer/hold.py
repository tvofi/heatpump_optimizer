from datetime import timedelta
from .store import QuarantiningStore
MAX_HOLD = timedelta(hours=6)
def make(hass, entry_id):
    return QuarantiningStore(hass, 1, f"heatpump_optimizer_{entry_id}_hold", lead=MAX_HOLD)
