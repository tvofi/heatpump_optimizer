DATA_ONLY = frozenset({"name"})

def placed(eff):
    return ({k: v for k, v in eff.items() if k in DATA_ONLY}, {k: v for k, v in eff.items() if k not in DATA_ONLY})

class MyFlow(ConfigFlow):
    def finish(self, collected):
        data, options = placed(collected)
        return self.async_create_entry(title="x", data=data, options=options)

def rename(hass, entry, name):
    hass.config_entries.async_update_entry(entry, data={"name": name})
