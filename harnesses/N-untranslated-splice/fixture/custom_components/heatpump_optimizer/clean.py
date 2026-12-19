"""Null-control fixture: placeholders carry only owned values."""
from homeassistant.exceptions import HomeAssistantError


class WindowError(ValueError):
    def __init__(self, reason, token):
        super().__init__(f"bad window {token}")
        self.reason, self.placeholders = reason, {"token": token}


def refuse(entry_ids, raw):
    try:
        parse(raw)
    except WindowError as err:
        raise HomeAssistantError(
            "refused", translation_domain="d", translation_key=f"w_{err.reason}",
            translation_placeholders={"entry_ids": entry_ids, **err.placeholders}) from err


def parse(raw):
    return raw
