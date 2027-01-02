"""Arm credit (#4658): the house's own heat under its floor plus 1 K at the horizon's end is bought back at the median price, not at the cheap quarter's."""
import os
from pathlib import Path
p = Path("custom_components/heatpump_optimizer/optimizer.py")
s = p.read_text()
a = '''        if source_price is not None:
            row_cost = partial(
                _source_capped, row_cost, source_price * self.config.price_weight)
'''
assert s.count(a) == 1
s = s.replace(a, '''        if "credit" in _ARM and (dearer := max(0.0, float(np.median(prices)) * self.config.price_weight - refill_price)) > 0.0:
            low = self.target if np.ndim(self.target) == 0 else min(self.target)
            down = max(0.0, float(low) - self.config.min_temp - 1.0)
            near, per = self._terminal_near_floor(rows[:len(stores(zone_table(params)))], down), dearer / max(cop_end, 1e-6)
            plain, k = row_cost, len(near)
            term_spec = (*term_spec, *near)

            def row_cost(term_values: Iterable[float]) -> float:
                values = list(term_values)
                return plain(values[:-k]) + per * sum(values[-k:])
''' + a)
b = '''    @staticmethod
    def _terminal_cost_batch(
'''
assert s.count(b) == 1
s = s.replace(b, '''    @staticmethod
    def _terminal_near_floor(rows: tuple[tuple[float, str, float, float], ...], down: float) -> tuple[tuple[float, str, float], ...]:
        return tuple((mass * share, name, cap - down) for mass, name, cap, share in rows)

''' + b)
q = p.with_suffix(".new"); q.write_text(s); os.replace(q, p)
