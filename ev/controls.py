from heatpump_optimizer import zone_learning as zl
with mock.patch.object(zl, "replay_params", lambda p, _c: p):
    uneven("control: heat split as configured", OFF, days=4)
uneven("the same with the weighing", OFF, days=4)
with mock.patch.object(zl, "carried", lambda p, s, e, r: s):
    uneven("control: slabs not carried", OFF, days=4)
with mock.patch.object(cm, "_learned_zone_temperature", (lambda real: lambda s, p, read=None, by_loss=False: real(s, p, read and (True, False, False, False), by_loss=by_loss))(cm._learned_zone_temperature)):
    uneven("control: level on the first group alone", RIGHT, days=4, sets=(23.5, 21.0, 21.0, 21.0))
uneven("the same on all groups", RIGHT, days=4, sets=(23.5, 21.0, 21.0, 21.0))
