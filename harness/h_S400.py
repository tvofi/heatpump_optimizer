from custom_components.heatpump_optimizer import store
print(store._sanitize({"a":(1.0,float("nan"))}),store._sanitize({"a":[1.0,float("nan")]}))
