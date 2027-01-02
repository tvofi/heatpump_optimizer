"""Who sees what, decided in one place for every page that shows one house to the whole home.

Every signed-in member reads; only an administrator gets entity ids, the pump's own
fault text and room names. A call that names no user reads as a member.
"""
from __future__ import annotations

from typing import Any


def is_admin(user: Any) -> bool:
    """Whether ``user`` may see what names a thing in the home."""
    return bool(user is not None and user.is_admin)


async def asked_by_admin(hass: Any, call: Any) -> bool:
    """:func:`is_admin` of the user behind an action call."""
    user_id = getattr(call.context, "user_id", None)
    return is_admin(await hass.auth.async_get_user(user_id) if user_id else None)
