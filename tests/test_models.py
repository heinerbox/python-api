import datetime
from decimal import Decimal

import pytest
from heinerbox.api.models import (
    AirTemperatureReading,
    FeatureCollection,
    HumidityReading,
    Location,
    NoiseLevelReading,
    ParticulateMassConcentrationReading,
    ParticulateNumberConcentrationReading,
)

from .utils import read_data_file


def test_air_temperature_json():
    data = FeatureCollection[AirTemperatureReading].model_validate_json(read_data_file("air_temperature.json"))
    assert len(data.features) == 10
    assert data.features[0].ts == datetime.datetime(2026, 9, 4, 16, 54,56,379093, datetime.timezone(datetime.timedelta(hours=2)))
    assert data.features[0].unit == "°C"
    assert data.features[0].value == Decimal("31.029")
    assert data.features[0].sensor == "bme280"
    assert data.features[0].box_id == 61
    assert data.features[0].box_name == "Heinerbox 47"
    assert data.features[0].location_id == 278

def test_air_temperature_geojson():
    data = FeatureCollection[AirTemperatureReading].model_validate_json(read_data_file("air_temperature.geojson"))
    assert len(data.features) == 10

def test_humidity():
    data = FeatureCollection[HumidityReading].model_validate_json(read_data_file("humidity.json"))
    assert len(data.features) == 5

def test_noise_level():
    data = FeatureCollection[NoiseLevelReading].model_validate_json(read_data_file("noise_level.json"))
    assert len(data.features) == 5

def test_particulate_mass_concentration():
    data = FeatureCollection[ParticulateMassConcentrationReading].model_validate_json(read_data_file("particulate_mass.json"))
    assert len(data.features) == 3
    assert data.features[0].nominal_size_nm == 1000

def test_particulate_number_concentration():
    data = FeatureCollection[ParticulateNumberConcentrationReading].model_validate_json(read_data_file("particulate_number.json"))
    assert len(data.features) == 3
    assert data.features[0].nominal_size_nm == 500

def test_locations_json():
    data = FeatureCollection[Location].model_validate_json(read_data_file("locations.json"))
    assert len(data.features) == 5
    assert data.features[0].location_id == 140
    assert data.features[0].name == "Heinheimer Straße"
    assert data.features[0].location_type == "StreetLamp"
    assert data.features[0].lon == pytest.approx(8.66133149)
    assert data.features[0].lat == pytest.approx(49.87837406)

def test_locations_geojson():
    data = FeatureCollection[Location].model_validate_json(read_data_file("locations.geojson"))
    assert len(data.features) == 5
