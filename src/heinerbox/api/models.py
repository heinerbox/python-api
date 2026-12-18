from datetime import datetime
from typing import Any, Union

from pydantic import BaseModel

from . import _generated as gen


class ReadingMixin:
    properties: Any

    @property
    def ts(self) -> datetime:
        return self.properties.ts

    @property
    def unit(self) -> str:
        return self.properties.unit

    @property
    def value(self) -> Any:
        return self.properties.value

    @property
    def sensor(self) -> str | None:
        return self.properties.acquisition.sensor_name

    @property
    def component_type(self) -> str | None:
        return self.properties.acquisition.component_type_name

    @property
    def box_id(self) -> int:
        return self.properties.acquisition.sensorbox.id

    @property
    def box_name(self) -> str:
        return self.properties.acquisition.sensorbox.name

    @property
    def location_id(self) -> int:
        return self.properties.acquisition.location_id

    @property
    def aggregation(self) -> gen.Aggregation:
        return self.properties.acquisition.aggregation


class AirTemperatureReading(ReadingMixin, gen.AirTemperatureSerializerFeature):
    pass

class HumidityReading(ReadingMixin, gen.HumiditySerializerFeature):
    pass

class NoiseLevelReading(ReadingMixin, gen.NoiseLevelSerializerFeature):
    pass

class ParticulateMassConcentrationReading(ReadingMixin, gen.ParticulateMassConcentrationSerializerFeature):
    @property
    def nominal_size_nm(self) -> int:
        return self.properties.nominal_size_nm

class ParticulateNumberConcentrationReading(ReadingMixin, gen.ParticulateNumberConcentrationSerializerFeature):
    @property
    def nominal_size_nm(self) -> int:
        return self.properties.nominal_size_nm


ReadingTypes = Union[AirTemperatureReading, HumidityReading, NoiseLevelReading, ParticulateMassConcentrationReading, ParticulateNumberConcentrationReading]

def matches_sensor(reading: ReadingMixin, sensor: str)-> bool:
    """True if `sensor` equals the reading's sensor_name or component_type_name (ignoring case)"""
    if len(sensor) == 0:
        return False
    sen = sensor.casefold()
    return sen == (reading.sensor or "").casefold() or sen == (reading.component_type or "").casefold()



class FeatureCollection[T](BaseModel):
    type: str
    features: list[T]
    next: str | None = None
    license: dict | None = None

class Location(gen.MountingLocationSerializerFeature):
    @property
    def location_id(self) -> int:
        return self.properties.id

    @property
    def name(self) -> str:
        return self.properties.name

    @property
    def location_type(self) -> str:
        return self.properties.type

    @property
    def lon(self) -> float:
        return self.geometry["coordinates"][0]

    @property
    def lat(self) -> float:
        return self.geometry["coordinates"][1]
