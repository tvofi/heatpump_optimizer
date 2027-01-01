from custom_components.heatpump_optimizer.tariff import peak_tariff_hours as f
for s in (""," ","\n",";",",","07-19","07:00-19:00","x"): print(repr(s),f(s))
