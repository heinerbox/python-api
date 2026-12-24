import datetime

import pytest
import respx
from heinerbox import api as hb
from httpx import Response

from .utils import HTTP_MOCK_URL, read_data_file


@pytest.fixture
def locations_fixture():
    with respx.mock(base_url=HTTP_MOCK_URL, assert_all_called=False) as respx_mock:
        respx_mock.get("locations/", params={"limit": "500"}, name="locations").respond(
            200, text=read_data_file("locations_page_1.json")
        )
        respx_mock.get("locations/", params={"limit": "1", "offset": "1"}, name="locations_page_2").respond(
            200, text=read_data_file("locations_page_2.json")
        )
        respx_mock.get("locations/201/", name="location_201").respond(
            200, text=read_data_file("location_201.json")
        )
        respx_mock.get("locations/202/", name="location_202").respond(
            200, text=read_data_file("location_202.json")
        )

        yield respx_mock

@pytest.fixture
def data_fixture():
    with respx.mock(base_url=HTTP_MOCK_URL + "data/", assert_all_called=False) as respx_mock:
        respx_mock.get("air-temperature/", params={"location": "201"}, name="air_temperature_201").respond(
            200, text=read_data_file("air_temperature_201.json")
        )
        respx_mock.get("humidity/", params={"location": "201", "limit": "100"}, name="humidity_201").respond(
            200, text=read_data_file("humidity_201.json")
        )
        respx_mock.get("humidity/", params={"location": "201", "limit": "500"}, name="humidity_201_large").respond(
            200, text=read_data_file("humidity_201.json")
        )
        respx_mock.get("humidity/", params={"location": "201", "limit": "3"}, name="humidity_201_limit_3").respond(
            200, text=read_data_file("humidity_201.json")
        )
        respx_mock.get("noise-level/", params={"location": "201"}, name="noise_level_201").respond(
            200, text=read_data_file("noise_level_201.json")
        )
        respx_mock.get("particulate-mass/", params={"location": "201"}, name="particulate_mass_201").respond(
            200, text=read_data_file("particulate_mass_201.json")
        )
        respx_mock.get("particulate-number/", params={"location": "201"}, name="particulate_number_201").respond(
            200, text=read_data_file("particulate_number_201.json")
        )

        pagination_query = {"location": "201,202", "limit": "500"}
        respx_mock.get("humidity/", params__eq=pagination_query, name="humidity_page_1").respond(
            200, text=read_data_file("humidity_page_1.json")
        )
        respx_mock.get("humidity/", params__eq={**pagination_query, "cursor": "page-2"}, name="humidity_page_2").respond(
            200, text=read_data_file("humidity_page_2.json")
        )
        respx_mock.get("humidity/", params__eq={**pagination_query, "cursor": "page-3"}, name="humidity_page_3").respond(
            200, text=read_data_file("humidity_page_3.json")
        )

        pagination_query = {"location": "201,202", "limit": "3"}
        respx_mock.get("humidity/", params__eq=pagination_query, name="humidity_limit_1").respond(
            200, text=read_data_file("humidity_page_1.json")
        )

        respx_mock.get("humidity/", params__eq={"limit": "100"}, name="humidity_no_location").respond(
            200, text=read_data_file("humidity_201.json")
        )

        START = datetime.datetime(2027, 1, 1, 0, 1, tzinfo=datetime.UTC)
        END = START + datetime.timedelta(hours=1)
        respx_mock.get("humidity/", params__eq={"location": "201,202", "limit": "100", "from": START.isoformat(), "until": END.isoformat()}, name="humidity_timed").respond(
            200, text=read_data_file("humidity_201.json")
        )

        START_P2 = datetime.datetime(2027, 1, 1, 0, 1, tzinfo=datetime.timezone(datetime.timedelta(hours=2)))
        END_P2 = START_P2 + datetime.timedelta(hours=1)
        respx_mock.get("humidity/", params__eq={"location": "201,202", "limit": "100", "from": START_P2.isoformat(), "until": END_P2.isoformat()}, name="humidity_timed_plus_2").respond(
            200, text=read_data_file("humidity_201.json")
        )

        yield respx_mock

@pytest.fixture
def empty_data_fixture():
    with respx.mock(base_url=HTTP_MOCK_URL, assert_all_called=False) as respx_mock:
        respx_mock.get("data/humidity/", params={"location": "400"}).respond(
            200, text=read_data_file("data_empty.json")
        )
        respx_mock.get("data/air-temperature/").respond(
            400, text=read_data_file("error_400.json")
        )
        respx_mock.get("locations/404/").respond(
            404, text=read_data_file("error_404.json")
        )
        respx_mock.get("locations/500/").respond(
            500
        )

        yield respx_mock


def test_list_boxes_pagination(locations_fixture):
    hb.Heinerbox.list()

    assert locations_fixture["locations"].called
    assert locations_fixture["locations_page_2"].called


def test_box_location_is_cached(locations_fixture):
    box = hb.Heinerbox.get(201)
    assert not locations_fixture["location_201"].called

    box.location
    box.location

    assert locations_fixture["location_201"].call_count == 1


def test_single_location_history(data_fixture):
    box = hb.Heinerbox.get(201)

    box.history.air_temperature()
    assert data_fixture["air_temperature_201"].called

    box.history.humidity()
    assert data_fixture["humidity_201"].called

    box.history.humidity(sensor="bme280")
    assert data_fixture["humidity_201_large"].called

    box.history.noise_level()
    assert data_fixture["noise_level_201"].called

    box.history.particulate_mass_concentration()
    assert data_fixture["particulate_mass_201"].called

    box.history.particulate_number_concentration()
    assert data_fixture["particulate_number_201"].called


def test_many_locations_history_with_lazy_pagination(data_fixture):
    boxes = hb.Heinerbox.get_many([201, 202])

    it = boxes.history.humidity_iter()
    next(it)
    assert data_fixture["humidity_page_1"].called
    assert not data_fixture["humidity_page_2"].called

    next(it)
    next(it)
    assert data_fixture["humidity_page_2"].called
    assert not data_fixture["humidity_page_3"].called

    next(it)
    next(it)
    assert data_fixture["humidity_page_3"].called

    next(it)
    with pytest.raises(StopIteration):
        next(it)


def test_limit_pagination_cap(data_fixture):
    boxes = hb.Heinerbox.get_many([201, 202])

    boxes.history.humidity(limit=3)
    assert data_fixture["humidity_limit_1"].called
    assert data_fixture["humidity_page_2"].called
    assert not data_fixture["humidity_page_3"].called


def test_start_end_query_utc(data_fixture):
    boxes = hb.Heinerbox.get_many([201, 202])

    boxes.history.humidity(start=datetime.datetime(2027, 1, 1, 0, 1, tzinfo=datetime.UTC), end=datetime.datetime(2027, 1, 1, 1, 1, tzinfo=datetime.UTC))
    assert data_fixture["humidity_timed"].called


def test_start_end_query_timezone(data_fixture):
    boxes = hb.Heinerbox.get_many([201, 202])

    boxes.history.humidity(start=datetime.datetime(2027, 1, 1, 0, 1, tzinfo=datetime.timezone(datetime.timedelta(hours=2))), end=datetime.datetime(2027, 1, 1, 1, 1, tzinfo=datetime.timezone(datetime.timedelta(hours=2))))
    assert data_fixture["humidity_timed_plus_2"].called


def test_all_sends_no_location(data_fixture):
    hb.Heinerbox.all().history.humidity()

    assert data_fixture["humidity_no_location"].called

def test_empty_data(empty_data_fixture):
    data = hb.Heinerbox.get(400).history.humidity()
    assert len(data) == 0

def test_400_error(empty_data_fixture):
    with pytest.RaisesExc(hb.InvalidRequestError) as exc:
        hb.Heinerbox.get(400).history.air_temperature()
    assert exc.value.status == 400

def test_404_error(empty_data_fixture):
    with pytest.RaisesExc(hb.NotFoundError) as exc:
        hb.Heinerbox.get(404).location
    assert "Not found." in exc.value.detail
    assert exc.value.status == 404

def test_500_error(empty_data_fixture):
    with pytest.RaisesExc(hb.HeinerboxHTTPError) as exc:
        hb.Heinerbox.get(500).location
    assert exc.value.status == 500

