def resolve_currency(hass): return hass.config.currency or "SEK"
def feed_currency(hass, feed): return None
def figure_currency(hass, feed, adopted=None): return feed_currency(hass, feed) or adopted or resolve_currency(hass)
