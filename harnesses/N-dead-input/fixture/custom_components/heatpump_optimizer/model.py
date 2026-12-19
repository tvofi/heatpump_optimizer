from .const import CONF_ALPHA


def plan(config):
    return config.get(CONF_ALPHA, 0.0) + config.get("beta", 0.0)
