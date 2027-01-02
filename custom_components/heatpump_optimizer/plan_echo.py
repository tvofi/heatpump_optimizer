"""Whether the metered power is only the plan's own word back (#5133).

Without a heat reading the COP learner folds ``scale x asked / metered``. Where
the pump delivers the heat asked, a learned scale changes the next ask and the
reading comes to rest. A pump that draws the electrical power it is asked for
answers with the same ratio whatever the scale: every fold asks for the next,
and a meter 2 % off walks the scale to its clamp. ``PlanEcho`` watches the folds
themselves: once the scale has walked a good way, did the draw answer? It holds
nothing back and moves nothing until it says no, so a house whose pump delivers
the heat learns as it always did.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from .const import COP_SCALE_MAX, COP_SCALE_MIN, finite_float
from .thermal_model import InstallCapability

#: The intervals a mean stands for: both running means move by one part in this many.
ECHO_ROWS = 24
#: How far the scale walks, as a log, before the draw is asked whether it
#: answered: 35 %. A model's error drifting that far with the weather, and the
#: scale following it, is the one thing that looks the same.
ECHO_WALK = 0.3
#: The walk judged at a clamp, where it can grow no longer: 5 %.
ECHO_CLAMPED = 0.05
#: The share of the walk the draw answers, 1 for a pump that delivers the heat
#: and 0 for an echo; at or under this it did not.
ECHO_ANSWER = 0.25
#: A ratio this near 1, as a log, walks the scale nowhere worth stopping.
ECHO_LEAST = 0.01
#: How far the ratio may leave the one it echoed at, as a log, before the
#: finding is void: another pump, another control, or a wrong finding.
ECHO_BAND = 0.07


@dataclass
class PlanEcho:
    """The watch: where the walk began, the running means, and what it found."""

    #: The running means of log scale and of log metered over asked, and how many rows they hold.
    scale: float = 0.0
    ratio: float = 0.0
    rows: int = 0
    #: Both means where the walk began; None until ``ECHO_ROWS`` rows are in.
    began_scale: float | None = None
    began_ratio: float | None = None
    #: The ratio the pump was found to echo the plan at; None: it was not.
    echo: float | None = None
    #: The scale owes the configured one, once: what was folded read the plan.
    restore_due: bool = False
    #: A walk too short at a clamp was begun again from the configured scale, once.
    reseeded: bool = False

    def echoes(self, cop_scale: float, asked_kw: float, drawn_kw: float, install: InstallCapability) -> bool:
        """Read one interval about to fold; True where its draw is the plan's echo.

        Never on an install that reads its heat or its COP. Where the plan
        writes the compressor's power itself it needs no finding out. Otherwise
        the walk is judged once it is ``ECHO_WALK`` long, or has met a clamp.
        One that meets it after less than half of that says little: it starts
        again from the configured scale, once, and is judged there next time."""
        if install.reads_cop:
            return False
        self._mean(math.log(cop_scale), math.log(drawn_kw / max(asked_kw, 1e-6)))
        if install.plan_writes_power():
            self.restore_due = self.restore_due or self.echo is None
            self.echo = self.ratio
        if self.echo is not None:
            if abs(self.ratio - self.echo) <= ECHO_BAND:
                return True
            self._begin(None)
        return self.rows >= ECHO_ROWS and self._judge(not COP_SCALE_MIN < cop_scale < COP_SCALE_MAX)

    def _judge(self, clamped: bool) -> bool:
        """Begin a walk, or judge the one under way: True where it reads an echo, or starts again."""
        begun = self.began_scale is not None and self.began_ratio is not None
        walked = self.scale - (self.began_scale or 0.0) if begun else 0.0
        if clamped and not self.reseeded and abs(walked) < ECHO_WALK / 2.0:
            self.reseeded = self.restore_due = True
            self._begin(None)
            return True
        if not begun:
            self._begin(self.scale)
        if abs(walked) < (ECHO_CLAMPED if clamped else ECHO_WALK):
            return False
        answered = (self.ratio - (self.began_ratio or 0.0)) / walked > ECHO_ANSWER or abs(self.ratio) < ECHO_LEAST
        if not answered:
            self.echo, self.restore_due, self.began_scale = self.ratio, True, None
            return True
        self._begin(self.scale)
        return False

    def _mean(self, scale: float, ratio: float) -> None:
        """Take one interval into both running means."""
        self.rows += 1
        step = 1.0 / min(self.rows, ECHO_ROWS)
        self.scale += step * (scale - self.scale)
        self.ratio += step * (ratio - self.ratio)

    def _begin(self, scale: float | None) -> None:
        """Begin the walk at the means as they stand, or (None) on fresh ones."""
        self.echo, self.began_scale, self.began_ratio = None, scale, None if scale is None else self.ratio
        if scale is None:
            self.rows = 0

    def as_dict(self) -> dict[str, Any]:
        """The watch under its key in the stored COP record, once it has read an interval."""
        kept = {k: round(v, 6) if isinstance(v, float) else v for k, v in vars(self).items()}
        return {"echo": kept} if self != PlanEcho() else {}

    @classmethod
    def from_dict(cls, raw: Any) -> PlanEcho:
        """What :meth:`as_dict` stored; a watch with an unreadable mean starts over."""
        raw = raw.get("echo") if isinstance(raw, dict) else None
        raw = raw if isinstance(raw, dict) else {}
        kept = {k: finite_float(raw.get(k)) for k in ("scale", "ratio", "rows", "began_scale", "began_ratio", "echo")}
        watch = cls(restore_due=raw.get("restore_due") is True, reseeded=raw.get("reseeded") is True)
        if kept["scale"] is None or kept["ratio"] is None or kept["rows"] is None:
            return watch
        watch.scale, watch.ratio, watch.rows = kept["scale"], kept["ratio"], int(min(max(kept["rows"], 0.0), 1e6))
        if kept["began_scale"] is not None and kept["began_ratio"] is not None:
            watch.began_scale, watch.began_ratio = kept["began_scale"], kept["began_ratio"]
        watch.echo = kept["echo"]
        return watch
