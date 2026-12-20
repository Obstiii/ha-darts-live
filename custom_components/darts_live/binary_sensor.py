from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

KEYS = ["live","favorite"]

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities(Item(entry.runtime_data,key) for key in KEYS)

class Item(CoordinatorEntity,BinarySensorEntity):
    def __init__(self,c,key):
        super().__init__(c)
        self.key = key
        self._attr_unique_id = "darts_live_"+key
        self._attr_name = "DartsWM "+key
        self.entity_id = "binary_sensor.dartswm_"+key

    @property
    def is_on(self):
        v = self.coordinator.data.get(self.key)
        return len(v) if isinstance(v,list) else v

    @property
    def extra_state_attributes(self):
        v = self.coordinator.data.get(self.key)
        return {"items":v} if isinstance(v,list) else None
