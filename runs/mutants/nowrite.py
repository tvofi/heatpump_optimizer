from heatpump_optimizer import duty_switch as D
o = D.DutySwitchLearner.note_pass
import dataclasses
def f(self, when, ctx, pending): return o(self, when, dataclasses.replace(ctx, last_write_at=None) if dataclasses.is_dataclass(ctx) else ctx._replace(last_write_at=None), pending)
D.DutySwitchLearner.note_pass = f
