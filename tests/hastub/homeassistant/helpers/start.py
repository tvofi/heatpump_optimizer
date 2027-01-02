"""Stand-in for ``homeassistant.helpers.start``."""
from homeassistant.core import CoreState


def async_at_started(hass, at_start_cb):
    """Call ``at_start_cb`` once Home Assistant has started, as upstream: at once where it runs, else on the event.

    The event's wait lands on ``hass.at_started``, for a test to fire; the returned cancel removes it.
    """
    if hass.state is CoreState.running:
        at_start_cb(hass)
        return lambda: None
    waiting = getattr(hass, "at_started", None)
    if waiting is None:
        waiting = hass.at_started = []
    waiting.append(at_start_cb)

    def _cancel():
        if at_start_cb in waiting:
            waiting.remove(at_start_cb)

    return _cancel
