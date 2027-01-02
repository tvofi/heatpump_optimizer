"""A home whose rooms the plan keeps warmer than the thermostat on bought heat: 30 equal days booked through the ledger."""
import sys; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import ledger as L
T0=datetime(2026,1,1,tzinfo=timezone.utc)
# base 1.5 kW all day; house holds 1 degree more: 0.15 kW/K / COP 3 = 0.05 kW more; prices 0.5 x12 h, 2.5 x12 h
for tag,water_spared in (("no hot water",0.),("hot water spares 2 kWh a day",2.)):
    led=L.MonthlyLedger()
    for h in range(720):
        cheap=h%24<12; kw=(2*(1.5+.05)-water_spared/12) if cheap else 0.
        led.observe_spot_and_settle_savings(T0+timedelta(hours=h),.5 if cheap else 2.5,{"baseline_kw":1.5,"power":kw,"stored_kw_th":0.,"comfort_kw":-.05,"steady_cop":3.},kw,1.)
    r=L.build_savings_row(led,"2026-01",datetime(2026,3,1,tzinfo=timezone.utc))
    print(tag,{k:r[k] for k in("savings_sek","cheaper_hours_sek","less_energy_sek","cooler_rooms_sek","stored_heat_sek","comfort_sek")})
