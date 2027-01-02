"""Home Assistant's issue registry as it behaves, for the probes: ignored flags, a restart, inactive rows.

Ported by reading helpers/issue_registry.py of Home Assistant: a create of a known id replaces the entry and keeps
``created`` and ``dismissed_version``; a delete drops the row; a restart brings a persistent row back active and a
non-persistent one back inactive, its text, severity and data gone, its ``dismissed_version`` kept.
"""
from __future__ import annotations

import dataclasses
from types import SimpleNamespace
from typing import Any

from homeassistant.helpers import issue_registry as ir


@dataclasses.dataclass(frozen=True)
class Row:
    active: bool
    data: Any
    dismissed_version: str | None
    domain: str
    is_fixable: bool | None
    is_persistent: bool
    issue_id: str
    severity: Any
    translation_key: str | None
    translation_placeholders: dict | None
    learn_more_url: str | None = None


class Registry:
    def __init__(self) -> None:
        self.issues: dict[tuple[str, str], Row] = {}
        self.log: list[tuple[str, str]] = []

    def create(self, hass, domain, issue_id, *, is_fixable, severity, translation_key, is_persistent=False, data=None,
               translation_placeholders=None, learn_more_url=None, **_k) -> None:
        old = self.issues.get((domain, issue_id))
        self.issues[(domain, issue_id)] = Row(
            True, data, old.dismissed_version if old else None, domain, is_fixable, is_persistent, issue_id, severity,
            translation_key, translation_placeholders, learn_more_url)
        self.log.append(("create" if old is None else "update", issue_id))

    def delete(self, hass, domain, issue_id) -> None:
        if self.issues.pop((domain, issue_id), None) is not None:
            self.log.append(("delete", issue_id))

    def ignore(self, domain, issue_id, on=True) -> None:
        self.issues[(domain, issue_id)] = dataclasses.replace(
            self.issues[(domain, issue_id)], dismissed_version="2026.12.0" if on else None)

    def restart(self) -> None:
        for key, row in list(self.issues.items()):
            if not row.is_persistent:
                self.issues[key] = dataclasses.replace(
                    row, active=False, data=None, is_fixable=None, severity=None, translation_key=None,
                    translation_placeholders=None, learn_more_url=None)

    def shown(self) -> dict[str, str]:
        """What the repairs page lists: active and not ignored."""
        return {i: str(r.translation_key) for (_d, i), r in sorted(self.issues.items()) if r.active and not r.dismissed_version}

    def rows(self) -> dict[str, str]:
        return {i: ("" if r.active else "inactive ") + ("ignored " if r.dismissed_version else "") + str(r.translation_key)
                for (_d, i), r in sorted(self.issues.items())}


def install() -> Registry:
    reg = Registry()
    ir.async_create_issue = reg.create
    ir.async_delete_issue = reg.delete
    ir.async_get = lambda hass: SimpleNamespace(issues=reg.issues)
    ir.async_ignore_issue = lambda hass, domain, issue_id, ignore: reg.ignore(domain, issue_id, ignore)
    return reg
