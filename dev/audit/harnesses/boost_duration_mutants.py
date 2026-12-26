"""R11-OWNER-BOOST-DURATION's mutation proof, reproducible.

Each mutant replaces one line of a production file in place, runs
tests/boost_duration.py (the Python sites) or tests/card.mjs (the card's),
and restores the file. It prints each mutant's exit status and the names of
the checks that went red. ``M0`` is the null mutant (a comment edit) and must
fail nothing; every other mutant must fail at least one check: either exits
non-zero.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/boost_duration_mutants.py [--no-card]

Run from the repository root on a clean checkout; the file is restored even
when a run raises. tests/card.mjs reads the payload tests/plan_view.py writes,
so run that first for the card mutants; ``--no-card`` skips them.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mutant_guard  # noqa: E402 -- restores on a kill and refuses a leftover mutant

PKG = "custom_components/heatpump_optimizer/"
PY = ([sys.executable, "tests/boost_duration.py"], 300)
CARD = (["node", "tests/card.mjs"], 1800)
MUTANTS = {
    "M0-null (comment edit)": (PKG + "boost.py", PY,
        "    # A length is stored only when it is not the switch's two hours, so a\n",
        "    # A length is stored only when it is not the switch's two hours (null mutant), so a\n"),
    "M1-bounds-dropped (any length a boost)": (PKG + "boost.py", PY,
        "    return not BOOST_MIN <= length <= BOOST_MAX\n",
        "    return False\n"),
    "M2-extension-uncapped": (PKG + "boost.py", PY,
        "        if utc_elapsed_seconds(until, cap) > 0:\n",
        "        if False:\n"),
    "M3-clock-step-on-the-window (the length lookup dropped)": (PKG + "boost.py", PY,
        "                self.until, channel, end, now, self.length_of(channel), settle=True\n",
        "                self.until, channel, end, now, _BOOST_WINDOW, settle=True\n"),
    "M4-interval-start-on-the-window": (PKG + "boost.py", PY,
        "        return self.space_since or utc_shift(end, -self.length_of(CHANNEL_SPACE))\n",
        "        return self.space_since or utc_shift(end, -_BOOST_WINDOW)\n"),
    "M5-length-always-stored (the two-hour guard dropped)": (PKG + "boost.py", PY,
        "        if held.length_of(channel) != _BOOST_WINDOW:\n",
        "        if True:\n"),
    "M6-tail-capped-at-window": (PKG + "boost.py", PY,
        "    if boosted is None or boosted >= BOOST_MAX:\n",
        "    if boosted is None or boosted >= _BOOST_WINDOW:\n"),
    "M7-projection-on-two-hour-tail": (PKG + "boost.py", PY,
        "            end, settle_tail(self._boosted_with(end, self.space_since)))\n",
        "            end, SPACE_SETTLE_TAIL)\n"),
    "M8-restored-block-unheld": (PKG + "boost.py", PY,
        "                held._expire_one(held.blocked, channel, parsed_block, now, _BLOCK_LEAD, settle=False)\n",
        "                pass\n"),
    "M9-restored-length-dropped": (PKG + "boost.py", PY,
        "        self.length[channel] = length\n",
        "        pass\n"),
    "M9b-restored-boost-unheld": (PKG + "boost.py", PY,
        "        self._expire_one(self.until, channel, end, now, length, settle=False)\n",
        "        pass\n"),
    "M10-extension-restarts": (PKG + "boost.py", PY,
        "        if start is None or not self.active(channel, now):\n",
        "        if True:\n"),
    "M11-switch-window-unpublished": (PKG + "switch.py", PY,
        "            return _boost_window(boost.held_for(self.coordinator), self._channel)\n",
        "            return None\n"),
    "M12-tankless-not-refused": (PKG + "services.py", PY,
        "    if active and channel == boost.CHANNEL_DHW and tankless:\n",
        "    if False:\n"),
    "M13-service-unscoped (entry_id ignored)": (PKG + "services.py", PY,
        "    targets = _loaded_entries(hass, call.data.get(\"entry_id\"))\n",
        "    targets = _loaded_entries(hass)\n"),
    "M14-range-unchecked": (PKG + "services.py", PY,
        "    if length is None or boost.length_refused(length):\n",
        "    if False:\n"),
    "M15-unholdable-length-unrefused (nan, inf read as no length)": (PKG + "services.py", PY,
        "    if length is None or boost.length_refused(length):\n",
        "    if length is not None and boost.length_refused(length):\n"),
    "C1-card-device-fallback-dropped": (PKG + "www/heatpump-optimizer-card.js", CARD,
        "    const find = (suffix, key) => planTwin(plan, \"switch\", suffix) || deviceTwin(plan, \"switch\", key);\n",
        "    const find = (suffix, key) => planTwin(plan, \"switch\", suffix);\n"),
    "C2-card-call-unscoped": (PKG + "www/heatpump-optimizer-card.js", CARD,
        "    const data = { channel, ...fields, entry_id: entryId };\n",
        "    const data = { channel, ...fields };\n"),
    "C4-card-unscoped-on-no-entry (the round-1 spread restored)": (PKG + "www/heatpump-optimizer-card.js", CARD,
        "    if (!entryId) return this._refused(channel, L(\"boost.no_entry\"));\n"
        "    const data = { channel, ...fields, entry_id: entryId };\n",
        "    const data = { channel, ...fields, ...(entryId ? { entry_id: entryId } : {}) };\n"),
    "C5-card-no-entry-guard-dropped": (PKG + "www/heatpump-optimizer-card.js", CARD,
        "    if (!entryId) return this._refused(channel, L(\"boost.no_entry\"));\n",
        ""),
    "C3-card-refusal-keeps-starting": (PKG + "www/heatpump-optimizer-card.js", CARD,
        "    this._settle(channel);\n    this.errors[channel] = text;\n",
        "    this.errors[channel] = text;\n"),
}


def main() -> int:
    card = "--no-card" not in sys.argv
    mutant_guard.arm(sorted({m[0] for m in MUTANTS.values()}), root=pathlib.Path.cwd())
    status = 0
    for name, (path, (cmd, timeout), a, b) in MUTANTS.items():
        if cmd[0] == "node" and not card:
            print(f"{name}: SKIPPED (--no-card)")
            continue
        target = pathlib.Path(path)
        orig = target.read_text()
        if orig.count(a) != 1:
            print(f"{name}: SITE NOT FOUND")
            status = 1
            continue
        target.write_text(orig.replace(a, b))
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        finally:
            target.write_text(orig)
        fails = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("FAIL")]
        print(f"{name}: exit {r.returncode}, {len(fails)} check(s) red")
        for f in fails:
            print(f"    {f[:160]}")
        if name.startswith("M0") == (r.returncode != 0):
            status = 1
    print("MUTANTS: " + ("as expected" if status == 0 else "UNEXPECTED"))
    return status


if __name__ == "__main__":
    sys.exit(main())
