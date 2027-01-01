"""Minimal stand-in for ``homeassistant.core``."""


import enum


class CoreState(enum.Enum):
    """Upstream's states of a run."""

    not_running = "NOT_RUNNING"
    starting = "STARTING"
    running = "RUNNING"
    stopping = "STOPPING"
    final_write = "FINAL_WRITE"
    stopped = "STOPPED"


class HomeAssistant:
    pass


class Event:
    """One fired event: its type and its data."""

    def __init__(self, event_type, data=None) -> None:
        self.event_type = event_type
        self.data = data or {}

    def __class_getitem__(cls, _item):
        return cls


class Context:
    """Who triggered something; upstream's constructor and equality by ``id``."""

    def __init__(self, user_id=None, parent_id=None, id=None) -> None:  # noqa: A002
        import uuid

        self.id = id or uuid.uuid4().hex
        self.user_id = user_id
        self.parent_id = parent_id

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Context) and self.id == other.id

    __hash__ = None


class HassJob:
    """A job for Home Assistant to run; upstream's ``target`` and ``name``."""

    def __init__(self, target, name=None) -> None:
        self.target = target
        self.name = name


class ServiceCall:
    pass


class SupportsResponse:
    ONLY = "only"
    OPTIONAL = "optional"
    NONE = "none"


def callback(f):
    """Tag ``f`` as a loop callback, as upstream does (``_hass_callback``)."""
    setattr(f, "_hass_callback", True)
    return f


def is_callback(func) -> bool:
    """Check if function is safe to be called in the event loop."""
    return getattr(func, "_hass_callback", False) is True
