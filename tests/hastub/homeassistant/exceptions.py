"""Minimal Home Assistant exception hierarchy for the test stub.

Kept faithful to the real classes the integration relies on: the service layer
raises ``ServiceValidationError`` for bad input, and callers catch it (or its
base) rather than a bare ``ValueError``. So the stub must expose the same
inheritance for tests to exercise that path honestly.
"""


import functools
import json
from pathlib import Path


@functools.cache
def _english_exceptions(domain):
    """The ``exceptions`` block of the integration's English catalogue."""
    path = Path(__file__).resolve().parents[3] / "custom_components" / domain / "translations" / "en.json"
    return json.loads(path.read_text(encoding="utf-8")).get("exceptions", {}) if path.exists() else {}


class HomeAssistantError(Exception):
    """Base class for Home Assistant errors.

    Faithful to the real class on the one axis these tests read. A raise may
    carry ``translation_domain`` / ``translation_key`` /
    ``translation_placeholders`` and every one of them lands on the instance
    (defaulting to ``None``), which is what the frontend renders a
    translatable error from. A stub without those attributes would make every
    translation check pass vacuously by crashing on the kwargs instead.
    """

    def __init__(self, *args, **kwargs) -> None:
        """Initialize a Home Assistant error, keeping the translation kwargs."""
        self.translation_domain = kwargs.get("translation_domain")
        self.translation_key = kwargs.get("translation_key")
        self.translation_placeholders = kwargs.get("translation_placeholders")
        self.generate_message = bool(not args and self.translation_key and self.translation_domain)
        super().__init__(*((self.translation_key,) if self.generate_message else args))

    def __str__(self) -> str:
        """The message given, else the English text of the translation key (upstream ``exceptions.py:57-85``).

        Upstream reads the text from its translation cache
        (``helpers.translation.async_get_exception_message``: the last full
        stop goes, a placeholder nobody filled leaves the text as it is, an
        unknown key reads as itself). The stub reads the same catalogue from
        the integration's ``translations/en.json``.
        """
        if not self.generate_message:
            return super().__str__()
        text = _english_exceptions(self.translation_domain).get(self.translation_key, {}).get("message")
        if not text:
            return self.translation_key
        text = text.rstrip(".")
        try:
            return text.format(**self.translation_placeholders) if self.translation_placeholders else text
        except KeyError:
            return text


class ServiceValidationError(HomeAssistantError):
    """A service was called with invalid data."""


class Unauthorized(HomeAssistantError):
    """An action the calling user may not take (upstream ``exceptions.py``).

    The constructor is upstream's: the message is the class name, and a
    missing ``user_id`` is read off the context.
    """

    def __init__(
        self,
        context=None,
        user_id=None,
        entity_id=None,
        config_entry_id=None,
        perm_category=None,
        permission=None,
    ) -> None:
        super().__init__(self.__class__.__name__)
        self.context = context
        if user_id is None and context is not None:
            user_id = context.user_id
        self.user_id = user_id
        self.entity_id = entity_id
        self.config_entry_id = config_entry_id
        self.perm_category = perm_category
        self.permission = permission


class UnknownUser(Unauthorized):
    """A call made with a user id the auth store does not hold."""


class IntegrationError(HomeAssistantError):
    """Base class for errors raised during integration setup.

    It exists so a caller can catch every config-entry setup error at once,
    and the classes below hang off it. Not empty upstream: the real base's
    ``__str__`` falls back to the cause (``exceptions.py:198-203``), so an
    integration error raised ``from`` an underlying exception reports that
    exception when it carries no message of its own -- the shape
    ``async_config_entry_first_refresh`` produces (#924).
    """

    def __str__(self) -> str:
        """Return a human readable error, the cause's when there is none."""
        return super().__str__() or str(self.__cause__)


class ConfigEntryNotReady(IntegrationError):
    """A config entry could not finish setting up; retry later.

    The base class's first refresh raises this when the update fails
    (upstream: ``async_config_entry_first_refresh`` raises it unless
    ``last_update_success``). The integration's setup documents exactly that
    contract -- Home Assistant then runs the entry's ``async_on_unload``
    callbacks and nothing else (#236) -- so the stub carries the real class,
    not a look-alike, for a test to exercise the retry path honestly.
    """


class ConfigEntryAuthFailed(IntegrationError):
    """The config entry's credential was refused; reauthenticate.

    Upstream (``exceptions.py:218``): raised from an update, the base class
    latches the failure and starts the entry's reauth flow on a steady
    refresh. It lets it escape the first refresh, where setup marks the
    entry for reauthentication instead of retrying it (D10-s1-03).
    """


class UnsupportedStorageVersionError(HomeAssistantError):
    """The stored major version is newer than the code can read."""

    def __init__(self, storage_key: str, found_version: int, max_supported_version: int) -> None:
        super().__init__(
            f"Storage {storage_key} version {found_version} is newer than the "
            f"maximum supported version {max_supported_version}"
        )
