"""A layered combi store, built from pipe heights and heat balances and from nothing in the integration.

The shell is cut in layers. The pump charges it through two pairs of pipes: hot water enters the upper part and is taken back at the hot-water
return; heating enters the lower part and is taken back under it. What enters rises until it meets water at least as warm as itself, and
mixes everything on the way. The rooms' circuit takes from the lower part and gives back there; it reaches higher only when the lower part is as
warm as what lies above. Tap water is heated on its way up through a coil in the store, or drawn off the top through a plate exchanger.
Units: metres, litres, degC, kW, kWh, minutes.
"""
import numpy as np

KWH_PER_L_K = 1.163e-3


class Store:
    def __init__(self, litres=611.0, height=1.75, layers=35, hot_return=0.765, loss_w_k=2.9, mix_w_k=2.0, coil_kw_k=1.9, probe=1.25, low_probe=0.42, base=0.10, kind="coil", stir=0.0, one_pair=False, coil_eps=None, coil_low=0.5):
        self.z = base + (np.arange(layers) + 0.5) * height / layers
        self.c = np.full(layers, litres / layers * KWH_PER_L_K)
        self.loss, self.mix, self.coil, self.kind = loss_w_k / 1000 / layers, mix_w_k / 1000, coil_kw_k / layers, kind
        self.cut = int(np.searchsorted(self.z, hot_return))  # the first layer of the hot-water zone
        self.hot_from = 0 if one_pair else self.cut  # one pair of pipes: the hot-water charge takes its water back at the bottom too
        self.at, self.low_at = (int(np.argmin(np.abs(self.z - h))) for h in (probe, low_probe))
        self.stir = stir  # the share of each layer's distance from the mean that goes in a minute; 1 is a fully mixed store
        self.t = np.full(layers, 40.0)
        self.layer = None
        if coil_eps is not None:  # one coil of a stated effectiveness in a store of one temperature; ``coil_low`` of it lies below the hot-water return
            size, n = -np.log(1 - coil_eps), layers - self.cut
            self.layer = 1 - np.exp(-size * np.concatenate([np.full(self.cut, coil_low / self.cut), np.full(n, (1 - coil_low) / n)]))

    def heat(self):
        return float(self.c @ self.t)

    def _into(self, first, kwh):
        """``kwh`` spread from layer ``first`` up to where the mixed water would be colder than what lies above it (or, taken out, from the zone itself)."""
        t, c = self.t, self.c
        end = self.cut if first < self.cut else first + 1
        while True:
            mean = (c[first:end] @ t[first:end] + kwh) / c[first:end].sum()
            if end == len(t) or t[end] >= mean:
                break
            end += 1
        t[first:end] = mean

    def _settle(self):
        """Colder water never stays on warmer."""
        t, c = self.t, self.c
        if np.all(np.diff(t) >= -1e-9):
            return
        blocks = []
        for temp, cap in zip(t, c):
            blocks.append([temp * cap, cap, 1])
            while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
                b = blocks.pop()
                blocks[-1] = [x + y for x, y in zip(blocks[-1], b)]
        self.t = np.concatenate([np.full(n, e / cap) for e, cap, n in blocks])

    def step(self, hot_kw=0.0, heating_kw=0.0, rooms_kw=0.0, around=20.0, minutes=1.0):
        """One minute: charge above, charge below (negative: a defrost), what the rooms' circuit takes."""
        h = minutes / 60
        if hot_kw:
            self._into(self.hot_from, hot_kw * h)
        if heating_kw or rooms_kw:
            self._into(0, (heating_kw - rooms_kw) * h)
        flow = self.mix * np.diff(self.t) * h * (len(self.t) / 10)
        self.t[:-1] += flow / self.c[:-1]
        self.t[1:] -= flow / self.c[1:]
        self.t -= self.loss * (self.t - around) * h / self.c
        if self.stir:
            self.t += min(self.stir * minutes, 1.0) * (float(self.c @ self.t) / self.c.sum() - self.t)
        self._settle()

    def draw_from_top(self, kw, back, minutes=1.0):
        """The rooms' circuit piped to the upper part: water leaves at the probe's height and comes back at the bottom at ``back``. Returns the kW taken."""
        n = self.at + 1
        moved = max(kw, 0.0) * minutes / 60 / max(self.t[self.at] - back, 1.0)
        before = float(self.c @ self.t)
        for _ in range(20):
            part = np.minimum(moved / 20 / self.c[:n], 1.0)
            self.t[:n] += part * (np.concatenate([[back], self.t[:n - 1]]) - self.t[:n])
        self._settle()
        return (before - float(self.c @ self.t)) * 60 / minutes

    def tap(self, litres_min, inlet=10.0, minutes=1.0, store_kw=None):
        """``litres_min`` of tap water through the store; returns its temperature where it leaves."""
        if litres_min <= 0:
            return None
        w = litres_min * 60 * KWH_PER_L_K  # kW/K
        if self.kind == "station":  # a plate exchanger: hot from the top, back at the bottom at inlet + 5 K
            out = self.t[-1] - 3.0
            need = max(w * (out - inlet) * minutes / 60, 0.0)
            top, cold = self.t[-1], inlet + 5.0
            moved = need / max(top - cold, 1.0)  # kWh/K of store water moved down
            c = self.c[0]
            for _ in range(20):
                part = moved / 20 / c
                self.t = self.t + part * (np.concatenate([[cold], self.t[:-1]]) - self.t)
            self._settle()
            return float(out)
        t, share = inlet, 1 - np.exp(-self.coil / w)
        if self.kind == "tank":  # a small tank inside, always as warm as the store around it
            share = 1 - np.exp(-self.coil * 0.35 / w)
        for i in range(len(self.t)):
            up = (share if self.layer is None else self.layer[i]) * (self.t[i] - t)
            t += up
            self.t[i] -= w * up * minutes / 60 / self.c[i]
        self._settle()
        return float(t)

    @property
    def probe(self):
        return float(self.t[self.at])

    @property
    def low(self):
        return float(self.t[self.low_at])

    @property
    def hot_back(self):
        return float(self.t[self.hot_from])


class TwoTanks:
    """Two ordinary tanks beside each other: hot water on the pump's first valve port, the rooms' water on the second. Each is one mixed water."""

    def __init__(self, hot_litres=380.0, room_litres=125.0, loss_w_k=2.9, **_unused):
        self.c = np.array([room_litres, hot_litres]) * KWH_PER_L_K
        self.loss, self.t, self.z = loss_w_k / 2000, np.array([30.0, 47.0]), np.array([0.0, 9.0])

    def heat(self):
        return float(self.c @ self.t)

    def step(self, hot_kw=0.0, heating_kw=0.0, rooms_kw=0.0, around=20.0, minutes=1.0):
        self.t = self.t + (np.array([heating_kw - rooms_kw, hot_kw]) - self.loss * (self.t - around)) * minutes / 60 / self.c

    def tap(self, litres_min, inlet=10.0, minutes=1.0, store_kw=None):
        if litres_min <= 0:
            return None
        out = float(self.t[1])
        self.t[1] -= litres_min * minutes * KWH_PER_L_K * (out - inlet) / self.c[1]
        return out

    probe = property(lambda self: float(self.t[1]))
    low = property(lambda self: float(self.t[0]))
    hot_back = property(lambda self: float(self.t[1]))


class InnerTank(Store):
    """A tank in tank: the hot water stands in a vessel of ``inner`` litres hung in the store, over its whole height. Heat reaches it only through
    its wall (``wall_kw_k`` in all); tap water enters the vessel at the bottom and leaves at its top."""

    def __init__(self, litres=611.0, inner=150.0, wall_kw_k=0.5, **more):
        super().__init__(litres=litres - inner, **{k: v for k, v in more.items() if k != "kind"})
        n = len(self.t)
        self.ci, self.wall, self.inside = np.full(n, inner / n * KWH_PER_L_K), wall_kw_k / n, np.full(n, 40.0)

    def heat(self):
        return super().heat() + float(self.ci @ self.inside)

    def step(self, *a, minutes=1.0, **k):
        super().step(*a, minutes=minutes, **k)
        c = 1 / (1 / self.c + 1 / self.ci)
        moved = c * (self.t - self.inside) * (1 - np.exp(-self.wall / c * minutes / 60))
        self.t = self.t - moved / self.c
        self.inside = self.inside + moved / self.ci
        self._settle()
        self._calm()

    def _calm(self):
        """The vessel's own water: warm rises."""
        t, self.t = self.t, self.inside
        c, self.c = self.c, self.ci
        self._settle()
        self.inside, self.t, self.c = self.t, t, c

    def tap(self, litres_min, inlet=10.0, minutes=1.0, store_kw=None):
        if litres_min <= 0:
            return None
        got, part = 0.0, litres_min * minutes * KWH_PER_L_K / 20 / self.ci[0]
        for _ in range(20):
            got += float(self.inside[-1]) / 20
            self.inside = self.inside + part * (np.concatenate([[inlet], self.inside[:-1]]) - self.inside)
        return got
