from .currency import figure_currency, resolve_currency, feed_currency
class C:
    def cycle(self, hass, feed):
        self.currency = figure_currency(hass, feed, self.currency)
def _audit_units(hass, feed):
    if feed_currency(hass, feed) != resolve_currency(hass):
        return {"configured": resolve_currency(hass)}
