"""Whether the metered power is only the plan's own word back (#5133).

Without a heat reading the COP learner folds ``scale x asked / metered``. Where
the pump delivers the heat asked, the reading names the scale the walk comes to
rest at. A pump that draws the electrical power it is asked for answers with the
same share of the ask whatever the scale: every fold asks for the next, and a
meter a hair off walks the scale to its clamp. ``PlanEcho`` watches the folds
themselves: did the share stand still while the scale walked a good way? It holds
nothing back and moves nothing until it says so, so a house whose pump delivers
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
#: How far the scale walks, as a log, before the share is judged: 35 %.
ECHO_WALK = 0.3
#: The walk judged at a clamp, where it can grow no longer: 5 %.
ECHO_CLAMPED = 0.05
#: The share stood still where its mean moved by no more than this part of the
#: walk. A pump that delivers the heat moves it by the whole, at rest by none.
ECHO_STILL = 0.25
#: How far the share may leave the one it echoed at, as a log, before the
#: finding is void: another pump, another control, or a wrong finding.
ECHO_BAND = 0.07
#: No fold moves the scale this far, as a log: somebody else set it.
ECHO_JUMP = 0.06


@dataclass
class PlanEcho:
    """The watch: where the walk began, the running means, and what it found."""

    #: The running means of log scale and of log metered over asked, how many
    #: rows they hold, and the last row's log scale.
    scale: float = 0.0
    ratio: float = 0.0
    rows: int = 0
    last: float = 0.0
    #: The mean scale where the walk began, None until ``ECHO_ROWS`` rows are in,
    #: and the least and the most the mean share has been since.
    began: float | None = None
    low: float = 0.0
    high: float = 0.0
    #: The share the pump was found to echo the plan at; None: it was not.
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
            self._restart()
        return self.rows >= ECHO_ROWS and self._judge(not COP_SCALE_MIN < cop_scale < COP_SCALE_MAX)

    def _judge(self, clamped: bool) -> bool:
        """Begin a walk, or judge the one under way: True where it reads an echo, or starts again."""
        if self.began is None:
            self._begin()
        self.low, self.high = min(self.low, self.ratio), max(self.high, self.ratio)
        walked = abs(self.scale - (self.began or 0.0))
        if clamped and not self.reseeded and walked < ECHO_WALK / 2.0:
            self.reseeded = self.restore_due = True
            self._restart()
            return True
        if walked < (ECHO_CLAMPED if clamped else ECHO_WALK):
            return False
        if self.high - self.low > ECHO_STILL * walked:
            self._begin()
            return False
        self.echo, self.restore_due, self.began = self.ratio, True, None
        return True

    def _mean(self, scale: float, ratio: float) -> None:
        """Take one interval into both running means. Another hand set a scale that jumps: the watch
        starts over, and a finding that stands owes the configured scale again."""
        if self.rows and abs(scale - self.last) > ECHO_JUMP:
            if self.echo is None:
                self._restart()
            self.restore_due = self.echo is not None
        self.rows += 1
        step = 1.0 / min(self.rows, ECHO_ROWS)
        self.scale += step * (scale - self.scale)
        self.ratio += step * (ratio - self.ratio)
        self.last = scale

    def _begin(self) -> None:
        """Begin a walk at the means as they stand."""
        self.began, self.low, self.high = self.scale, self.ratio, self.ratio

    def _restart(self) -> None:
        """Fresh means, no walk, no finding."""
        self.rows, self.began, self.echo = 0, None, None

    def as_dict(self) -> dict[str, Any]:
        """The watch under its key in the stored COP record, once it has read an interval."""
        kept = {k: round(v, 6) if isinstance(v, float) else v for k, v in vars(self).items()}
        return {"echo": kept} if self != PlanEcho() else {}

    @classmethod
    def from_dict(cls, raw: Any) -> PlanEcho:
        """What :meth:`as_dict` stored; a watch with an unreadable figure starts over."""
        raw = raw.get("echo") if isinstance(raw, dict) else None
        raw = raw if isinstance(raw, dict) else {}
        watch = cls(restore_due=raw.get("restore_due") is True, reseeded=raw.get("reseeded") is True)
        kept = [finite_float(raw.get(k)) for k in ("scale", "ratio", "last", "low", "high", "rows")]
        figures = [v for v in kept if v is not None]
        if len(figures) == len(kept):
            watch.scale, watch.ratio, watch.last, watch.low, watch.high = figures[:-1]
            watch.rows = int(max(figures[-1], 0.0))
            watch.began, watch.echo = finite_float(raw.get("began")), finite_float(raw.get("echo"))
        return watch
