"""The schema library Home Assistant types its schemas with.

Home Assistant types its schemas with the package ``probatio``. At run time
Home Assistant >= 2026.x calls ``install_as_voluptuous()`` in
``homeassistant/__init__.py``, so ``import voluptuous`` IS probatio there; on
older supported Home Assistant (hacs.json floor 2025.6.0) it is the real
voluptuous. So the type checker reads probatio and the run imports voluptuous.
"""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import probatio as vol
else:
    import voluptuous as vol

__all__ = ["vol"]
