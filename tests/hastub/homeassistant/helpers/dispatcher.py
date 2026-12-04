"""Recording stand-in for ``homeassistant.helpers.dispatcher``.

Targets land on ``hass.dispatchers`` as ``{signal: [target, ...]}``, so a
leaked connection is visible, as ``event.py`` records state listeners. A send
runs each ``@callback`` target in place, as upstream runs a callback job on
the loop, and schedules a coroutine function's through
``hass.async_create_task``; a plain function is refused at connect, since
upstream would run it in an executor thread.
"""
from __future__ import annotations

import inspect


def async_dispatcher_connect(hass, signal, target):
    if not (getattr(target, "_hass_callback", False) or inspect.iscoroutinefunction(target)):
        raise TypeError(f"{target!r} is neither @callback nor a coroutine function")
    table = getattr(hass, "dispatchers", None)
    if table is None:
        table = hass.dispatchers = {}
    table.setdefault(signal, []).append(target)

    def remove() -> None:
        targets = table.get(signal, [])
        if target in targets:
            targets.remove(target)

    return remove


def async_dispatcher_send(hass, signal, *args) -> None:
    for target in list(getattr(hass, "dispatchers", {}).get(signal, ())):
        if inspect.iscoroutinefunction(target):
            hass.async_create_task(target(*args))
        else:
            target(*args)
