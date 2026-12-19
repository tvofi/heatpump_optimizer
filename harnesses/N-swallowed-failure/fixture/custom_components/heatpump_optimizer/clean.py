"""Null-control fixture: every operational handler re-raises, warns, latches or carries the error."""
import logging
from .log_latch import log_held
_LOGGER = logging.getLogger(__name__)


def _warn(what, err):
    _LOGGER.warning("failed %s: %s", what, err)


async def save(store, data):
    try:
        await store.async_save(data)
    except Exception as err:
        _LOGGER.warning("save failed: %s", err)


async def load(store):
    try:
        return await store.async_load()
    except OSError:
        raise


def parse(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fetch(owner, f):
    try:
        return f()
    except Exception as err:
        log_held(owner, "fetch", True, "fetch failed: %s", err)


def reason(f):
    try:
        f()
    except Exception as err:
        return str(err)


def helper(f):
    try:
        f()
    except Exception as err:
        _warn("helper", err)
