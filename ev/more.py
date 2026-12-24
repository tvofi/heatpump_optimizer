uneven("ratios off, level 1.25, 16 days", OFF, level=1.25, days=16)
uneven("first group's own loss off, 16 days", (1.3, 1.0, 1.0, 1.0), days=16)
uneven("last group's thermometer dead", OFF, days=4, dead=("sensor.g3",))
uneven("first group's own thermometer dead", OFF, days=4, dead=("sensor.g0",))
