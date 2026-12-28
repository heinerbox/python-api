import datetime
import itertools
from decimal import Decimal
from typing import DefaultDict

import matplotlib.pyplot as plt
from heinerbox import api as hb
from heinerbox.api.models import AirTemperatureReading

NOW = datetime.datetime.now(tz=datetime.UTC)
START = NOW - datetime.timedelta(hours=1)

def get_all_temperatures() -> dict[str | None, list[AirTemperatureReading]]:
    it = hb.Heinerbox.all().history.air_temperature_iter(start=START, end=NOW)

    reading_groups: dict[str | None, list[AirTemperatureReading]] = DefaultDict(list)
    for reading in it:
        reading_groups[reading.sensor].append(reading)

    return reading_groups

def plot_temperatures(grouped_readings: dict[str | None, list[AirTemperatureReading]]):
    for group, readings in grouped_readings.items():
        values: list[Decimal] = list(map(lambda r: r.value, readings))
        times: list[datetime.datetime] = list(map(lambda r: r.ts, readings))
        print(f"{group}: Values: {len(values)}")
        plt.plot(times, values, label=group)
        plt.legend()


plot_temperatures(get_all_temperatures())
plt.show()
