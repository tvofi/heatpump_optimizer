"""``homeassistant.helpers.sun`` as the integration reads it: whether the sun is up at home."""
import math
from datetime import timezone

from homeassistant.util import dt as dt_util


def is_up(hass, utc_point_in_time=None):
    """Upstream asks astral for the next sunrise and sunset; this is the sun's altitude itself,
    right to a few minutes. A home without coordinates is at 0, 0, upstream's own default."""
    when = (utc_point_in_time or dt_util.utcnow()).astimezone(timezone.utc)
    config = getattr(hass, "config", None)
    lat = math.radians(getattr(config, "latitude", None) or 0.0)
    day = when.timetuple().tm_yday
    tilt = math.radians(-23.44) * math.cos(2 * math.pi * (day + 10) / 365.24)
    hour = math.radians(15.0 * (when.hour + when.minute / 60.0 - 12.0) + (getattr(config, "longitude", None) or 0.0))
    return math.sin(lat) * math.sin(tilt) + math.cos(lat) * math.cos(tilt) * math.cos(hour) > math.sin(math.radians(-0.833))
