from custom_components.heatpump_optimizer import valve_store
import guard_pins
for k,v in guard_pins._cop_observed_refusal_pins().items(): print(bool(v),k)
