"""Recording stand-in for ``homeassistant.helpers.issue_registry``.

Destination: tests/hastub/homeassistant/helpers/issue_registry.py (T4a).

The v4.0.0 detectors raise repair issues (accuracy drift, compressor
degradation). What the tests need to pin is the wiring — that a trip
raises exactly one issue with the right translation key, and that
recovery or rollback deletes it. Issues therefore land on ``hass.issues`` as
``(domain, issue_id, kwargs)`` tuples with working deletion, mirroring
how ``event.py`` records state listeners.
"""
from __future__ import annotations

from types import SimpleNamespace


EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED = "repairs_issue_registry_updated"


class IssueSeverity:
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class IssueRegistry:
    """The raised issues under upstream's key, ``(domain, issue_id)``."""

    def __init__(self, hass) -> None:
        ignored = getattr(hass, "issues_ignored", None) or ()
        self.issues = {(domain, issue_id): _entry(domain, issue_id, kwargs, (domain, issue_id) in ignored)
                       for domain, issue_id, kwargs in getattr(hass, "issues", None) or ()}


def _entry(domain, issue_id, kwargs, ignored) -> SimpleNamespace:
    """Upstream's ``IssueEntry`` of one create: ``is_persistent`` False and ``data`` None where not given;
    up (``active``)."""
    return SimpleNamespace(**{"domain": domain, "issue_id": issue_id, "is_persistent": False, "data": None,
                              "severity": None,
                              "translation_placeholders": None, "translation_key": None, "active": True,
                              "dismissed_version": "stub" if ignored else None, **kwargs})


def async_get(hass) -> IssueRegistry:
    return IssueRegistry(hass)


def async_create_issue(hass, domain, issue_id, **kwargs) -> None:
    issues = getattr(hass, "issues", None)
    if issues is None:
        issues = []
        hass.issues = issues
    # Re-creating an existing issue updates it in real HA; the stub
    # mirrors that so a chatty detector shows as ONE issue, not a pile.
    issues[:] = [i for i in issues if i[:2] != (domain, issue_id)]
    issues.append((domain, issue_id, kwargs))


def async_delete_issue(hass, domain, issue_id) -> None:
    issues = getattr(hass, "issues", None)
    if issues:
        issues[:] = [i for i in issues if i[:2] != (domain, issue_id)]
    getattr(hass, "issues_ignored", set()).discard((domain, issue_id))


def async_ignore_issue(hass, domain, issue_id, ignore) -> None:
    """Upstream's: the row keeps its answer over a create of the same id, and loses it with a delete."""
    if (domain, issue_id) not in IssueRegistry(hass).issues:
        raise KeyError((domain, issue_id))
    if not hasattr(hass, "issues_ignored"):
        hass.issues_ignored = set()
    (hass.issues_ignored.add if ignore else hass.issues_ignored.discard)((domain, issue_id))
