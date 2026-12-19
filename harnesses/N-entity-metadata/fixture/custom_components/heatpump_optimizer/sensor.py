from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass

class _Base(SensorEntity):
    def __init__(self, coordinator): self.coordinator = coordinator
    @property
    def native_unit_of_measurement(self): return self._attr_native_unit_of_measurement
    @property
    def native_value(self): return self.coordinator.data.get(self._key)

class Indoor(_Base):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "°C"
    _attr_translation_key = "indoor_temperature"; _key = "indoor_temperature"

class Energy(_Base):
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = "kWh"
    _attr_translation_key = "energy"; _key = "measured_energy"

async def async_setup_entry(hass, entry, add):
    add([Indoor(entry.runtime_data), Energy(entry.runtime_data)])
