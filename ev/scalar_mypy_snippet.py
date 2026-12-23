from typing import Any


class Coord:
    _opt_config: Any

    def cycle(self) -> None:
        _bump(self._opt_config)


def _bump(cfg: float) -> None:
    setattr(cfg, "comfort_weight", 1.0)
