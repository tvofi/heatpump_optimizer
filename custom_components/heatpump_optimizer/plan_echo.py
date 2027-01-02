"""Whether the metered power is only the plan's own word back (#5133).

Without a heat reading the COP learner folds ``scale x asked / metered``. Where
the pump delivers the heat asked, the reading names the scale the walk comes to
rest at. A pump that draws the electrical power it is asked for answers with the
same share of the ask whatever the scale: every fold asks for the next, and a
meter a hair off walks the scale to its clamp. ``PlanEcho`` watches the folds
themselves: did the share stand still while the scale walked a good way? It holds
nothing back and moves nothing until it says so, so a house whose pump delivers
the heat learns as it always did. One watch reads one duty: a pump may deliver
its heating and make hot water at a power of its own.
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
#: The share stood still where its mean ended less than this part of the walk
#: further on. A pump that delivers the heat carries it on by the whole.
ECHO_STILL = 0.5
#: How far, as a log, the share may be from both of those, still where it began
#: and carried on by the walk: further, the pump itself changed, and the walk
#: begins again from there.
ECHO_LOST = 0.12
#: How far the share may leave the one it echoed at, as a log, before the
#: finding is void: another pump, another control, or a wrong finding.
ECHO_BAND = 0.07
#: No fold moves the scale this far, as a log: somebody else set it.
ECHO_JUMP = 0.06
#: A draw this near the pump's maximum is the maximum: it would be the same at
#: any ask above it, and says nothing of whether the pump follows.
ECHO_FULL = 0.97
#: An ask under this part of the maximum leaves room for a whole walk
#: (``ECHO_WALK``) above it: a full draw there answered it. Left out, the draws
#: kept would be the ones that scattered low.
ECHO_ROOM = 0.74
#: The mean scale this near a clamp, as a log, has come to stand there.
ECHO_EDGE = 0.01
_LOW, _HIGH = math.log(COP_SCALE_MIN), math.log(COP_SCALE_MAX)


def take_restore(*watches: PlanEcho) -> bool:
    """Whether one of ``watches`` owes the configured scale; paid by this answer."""
    owed = any(watch.restore_due for watch in watches)
    for watch in watches:
        watch.restore_due = False
    return owed


@dataclass
class PlanEcho:
    """The watch: where the walk began, the running means, and what it found."""

    #: The running means of log scale and of log metered over asked, how many
    #: rows they hold, and the log scale the last row left in force.
    scale: float = 0.0
    ratio: float = 0.0
    rows: int = 0
    #: The running variance of that share about its mean.
    spread: float = 0.0
    last: float = 0.0
    #: The mean scale and the mean share where the walk began, None until ``ECHO_ROWS`` rows are in.
    began: float | None = None
    share: float = 0.0
    #: The share the pump was found to echo the plan at; None: it was not.
    echo: float | None = None
    #: The scale owes the configured one, once: what was folded read the plan.
    restore_due: bool = False
    #: A walk too short at a clamp sent the scale back to the configured one.
    reseeded: bool = False

    def feed(self, read_scale: float, in_force: float, asked_kw: float, drawn_kw: float, max_kw: float,
             install: InstallCapability) -> None:
        """Take one measured interval, asked at ``read_scale``, whether it folds or not.

        The gates of a fold keep draws near the ask, whose mean stands near it at
        any scale. None on an install that reads its heat or its COP. Where the plan
        writes the compressor's power itself it needs no finding out. Otherwise
        the walk is judged once it is ``ECHO_WALK`` long, or has met a clamp.
        One that meets it after less than half of that says little: the scale
        goes back to the configured one, and ``ECHO_ROWS`` intervals there tell
        whether the share went with it. That is done once, and again only when a
        whole walk has been judged since, or a finding was void."""
        if install.reads_cop or (drawn_kw >= ECHO_FULL * max_kw and asked_kw >= ECHO_ROOM * max_kw):
            return
        self._mean(math.log(read_scale), math.log(in_force), math.log(drawn_kw / max(asked_kw, 1e-6)))
        if install.plan_writes_power():
            self.restore_due = self.restore_due or self.echo is None
            self.echo = self.ratio
        if self.echo is None:
            if self.rows >= ECHO_ROWS:
                self._judge()
        elif abs(self.ratio - self.echo) > self._band(ECHO_BAND):
            self._restart()
            self.reseeded = False

    def holds(self, install: InstallCapability) -> bool:
        """Whether no interval may fold: the draw is the plan's echo, or the configured scale is owed."""
        return (self.echo is not None or self.restore_due) and not install.reads_cop

    def _judge(self) -> None:
        """Begin a walk, or judge the one under way."""
        began = self.scale if self.began is None else self.began
        walked = self.scale - began
        moved = 0.0 if self.began is None else self.ratio - self.share
        if self.rows == ECHO_ROWS and self.began is not None:
            self._close(walked)
            return
        if min(abs(moved), abs(moved - walked)) > self._band(ECHO_LOST):
            self._restart()
            return
        if self.began is None:
            self.began, self.share = self.scale, self.ratio
        clamped = not _LOW + ECHO_EDGE < self.scale < _HIGH - ECHO_EDGE
        if clamped and not self.reseeded and abs(walked) < ECHO_WALK / 2.0:
            self.reseeded = self.restore_due = True
            self._restart()
            self.began, self.share = self.scale, self.ratio
        elif abs(walked) >= (ECHO_WALK / 2.0 if clamped else ECHO_WALK):
            self.reseeded = self.reseeded and clamped
            self._close(walked)

    def _close(self, walked: float) -> None:
        """Close the walk: an echo where the share stood still, else a new walk from here."""
        if (self.ratio - self.share) * walked >= ECHO_STILL * walked * walked:
            self.began, self.share = self.scale, self.ratio
        else:
            self.echo, self.restore_due, self.began = self.ratio, True, None

    def _mean(self, scale: float, in_force: float, ratio: float) -> None:
        """Take one interval into both running means. Another hand set a scale that jumps: the watch
        starts over, and a finding that stands owes the configured scale again."""
        if self.rows and abs(in_force - self.last) > ECHO_JUMP:
            if self.echo is None:
                self._restart()
            self.restore_due = self.echo is not None
        self.rows += 1
        step = 1.0 / min(self.rows, ECHO_ROWS)
        self.scale += step * (scale - self.scale)
        self.spread = (1.0 - step) * (self.spread + step * (ratio - self.ratio) ** 2)
        self.ratio += step * (ratio - self.ratio)
        self.last = in_force

    def _band(self, floor: float) -> float:
        """``floor``, or as far as the mean share strays by its own scatter: three times its standard error."""
        return max(floor, 3.0 * math.sqrt(self.spread / (2 * ECHO_ROWS)))

    def _restart(self) -> None:
        """Fresh means, no walk, no finding."""
        self.rows, self.began, self.echo = 0, None, None

    def as_dict(self, key: str = "echo") -> dict[str, Any]:
        """The watch under ``key`` in the stored COP record, once it has read an interval."""
        kept = {k: round(v, 6) if isinstance(v, float) else v for k, v in vars(self).items()}
        return {key: kept} if self.rows or self.reseeded or self.restore_due else {}

    @classmethod
    def from_dict(cls, raw: Any, key: str = "echo") -> PlanEcho:
        """What :meth:`as_dict` stored; a watch with an unreadable figure starts over."""
        raw = raw.get(key) if isinstance(raw, dict) else None
        raw = raw if isinstance(raw, dict) else {}
        watch = cls(restore_due=raw.get("restore_due") is True, reseeded=raw.get("reseeded") is True)
        kept = [finite_float(raw.get(k)) for k in ("scale", "ratio", "last", "share", "spread", "rows")]
        figures = [v for v in kept if v is not None]
        if len(figures) == len(kept):
            watch.scale, watch.ratio, watch.last, watch.share, spread = figures[:-1]
            watch.spread = max(spread, 0.0)
            watch.rows = int(max(figures[-1], 0.0))
            watch.began, watch.echo = finite_float(raw.get("began")), finite_float(raw.get("echo"))
        return watch
