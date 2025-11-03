import logging
import requests
from datetime import datetime, time
from homeassistant.components.sensor import SensorEntity
from .const import PERIODER

_LOGGER = logging.getLogger(__name__)
NORDPOOL_API = "https://www.nordpoolgroup.com/api/marketdata/page/10?currency=DKK&area={}"

def get_period_type(now: datetime):
    t = now.time()
    for start, end, navn in PERIODER:
        if start <= t <= end:
            return navn
    return "lav"

def get_sæson(now: datetime):
    return "vinter" if now.month in [10,11,12,1,2,3] else "sommer"

async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    if discovery_info is not None:
        async_add_entities([ElprisKombiSensor(discovery_info)], True)
    else:
        async_add_entities([ElprisKombiSensor(config)], True)

class ElprisKombiSensor(SensorEntity):
    def __init__(self, config):
        self._area = config.get("area", "DK2")
        self._include_vat = config.get("include_vat", False)
        self._tariffer = {
            "sommer": {
                "lav": config.get("sommer_lav", 6.46),
                "høj": config.get("sommer_høj", 9.68),
                "spids": config.get("sommer_spids", 25.18),
            },
            "vinter": {
                "lav": config.get("vinter_lav", 6.46),
                "høj": config.get("vinter_høj", 19.37),
                "spids": config.get("vinter_spids", 58.11),
            }
        }
        self._raadigheds = config.get("raadigheds_tarif", 14.52)
        self._infodning = config.get("infodningstarif", 0.19)
        self._attr_name = f"Elpris Kombi ({self._area})"
        self._attr_native_unit_of_measurement = "DKK/kWh"
        self._data = []
        self._state = None

    def update(self):
        try:
            resp = requests.get(NORDPOOL_API.format(self._area), timeout=10)
            data = resp.json()
            rows = data["data"]["Rows"]
            prices = []

            for row in rows:
                if "StartTime" not in row or not row.get("Columns"):
                    continue
                ts = datetime.fromisoformat(row["StartTime"].replace("Z", "+00:00"))
                val = row["Columns"][0].get("Value", "").replace(",", ".")
                try:
                    spot_øre = float(val)
                except:
                    continue

                sæson = get_sæson(ts)
                periode = get_period_type(ts)
                tarif = self._tariffer[sæson][periode]
                samlet_dkk = (spot_øre + tarif + self._raadigheds + self._infodning) / 100
                if self._include_vat:
                    samlet_dkk *= 1.25
                prices.append({"time": ts.isoformat(), "price_dkk": round(samlet_dkk, 4)})

            self._data = prices
            if prices:
                self._state = prices[0]["price_dkk"]
        except Exception as e:
            _LOGGER.error(f"Fejl ved hentning af elpris: {e}")

    @property
    def extra_state_attributes(self):
        return {
            "område": self._area,
            "moms": self._include_vat,
            "next_48h": self._data[:48],
            "tariffer": self._tariffer
        }

