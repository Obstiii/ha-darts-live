from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .model import EXTRA_STATS

PLAYER_KEYS = ("player", "sets", "legs", "average", "checkout", "max180",
               "highest_checkout", *EXTRA_STATS)
KEYS = ["status","match","calls","results","schedule","rankings"] + [f"{k}_{n}" for n in (1,2) for k in PLAYER_KEYS]

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities(Item(entry.runtime_data,key) for key in KEYS)

class Item(CoordinatorEntity,SensorEntity):
    def __init__(self,c,key):
        super().__init__(c)
        self.key = key
        self._attr_unique_id = "darts_live_"+key
        self._attr_name = "DartsWM "+key
        self.entity_id = "sensor.dartswm_"+key

    @property
    def native_value(self):
        v = self.coordinator.data.get(self.key)
        if self.key == "rankings":
            return (v or {}).get("date")
        return len(v) if isinstance(v,list) else v

    @property
    def extra_state_attributes(self):
        v = self.coordinator.data.get(self.key)
        data = self.coordinator.data
        if self.key == "rankings":
            return {"rows":(v or {}).get("rows", [])}
        if self.key == "status":
            return {k:data.get(k) for k in ("favorites", "updated_at", "countries", "player_ids", "mode", "source_day", "received", "matched",
                                                   "round", "throwing", "sets", "best_of", "statistics_at", "remaining_points")}
        if self.key == "schedule":
            return {"items":v, "tomorrow":data.get("tomorrow",[]), "fixtures":data.get("fixtures", [])}
        return {"items":v} if isinstance(v,list) else None
