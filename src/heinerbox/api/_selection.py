from collections.abc import Iterable, Iterator
from datetime import datetime
from functools import cached_property
from itertools import islice

from heinerbox.api._client import Client, Ordering, _build_rest_params
from heinerbox.api._default import get_default_client
from heinerbox.api._live import LiveStream
from heinerbox.api.models import (
    AirTemperatureReading,
    HumidityReading,
    Location,
    NoiseLevelReading,
    ParticulateMassConcentrationReading,
    ParticulateNumberConcentrationReading,
    ReadingTypes,
    matches_sensor,
)

_TYPE_URLS = {
    AirTemperatureReading: "data/air-temperature/",
    HumidityReading: "data/humidity/",
    NoiseLevelReading: "data/noise-level/",
    ParticulateMassConcentrationReading: "data/particulate-mass/",
    ParticulateNumberConcentrationReading: "data/particulate-number/",
}


class HistoryAccessor:
    selection: "Selection"

    def __init__(self, selection: "Selection") -> None:
        self.selection = selection

    def _iter[R: ReadingTypes](self, kind: type[R], start: datetime | None, end: datetime | None, *, sensor: str | None, ordering: Ordering | None = None, page_size: int | None = None) -> Iterator[R]:
        params = _build_rest_params(self.selection.location_ids, start, end, ordering, page_size=500 if sensor is not None else page_size or 500)
        readings = self.selection.client._paginate(_TYPE_URLS[kind], params, kind)

        if sensor is not None:
            readings = (r for r in readings if matches_sensor(r, sensor))

        return readings

    def _list[R: ReadingTypes](self, kind: type[R], start: datetime | None, end: datetime | None, *, sensor: str | None, ordering: Ordering | None = None, limit: int) -> list[R]:
        it = islice(self._iter(kind, start, end, sensor=sensor, ordering=ordering, page_size=min(limit, 500)), limit)
        return list(it)

    def air_temperature_iter(self, start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None)  -> Iterator[AirTemperatureReading]:
        return self._iter(AirTemperatureReading, start, end, sensor=sensor, ordering=ordering)

    def air_temperature(self, start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None, limit: int = 100) -> list[AirTemperatureReading]:
        return self._list(AirTemperatureReading, start, end, sensor=sensor, ordering=ordering, limit=limit)

    def humidity_iter(self, start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None)  -> Iterator[HumidityReading]:
        return self._iter(HumidityReading, start, end, sensor=sensor, ordering=ordering)

    def humidity(self,  start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None, limit: int = 100) -> list[HumidityReading]:
        return self._list(HumidityReading, start, end, sensor=sensor, ordering=ordering, limit=limit)

    def noise_level_iter(self, start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None)  -> Iterator[NoiseLevelReading]:
        return self._iter(NoiseLevelReading, start, end, sensor=sensor, ordering=ordering)

    def noise_level(self,  start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None, limit: int = 100) -> list[NoiseLevelReading]:
        return self._list(NoiseLevelReading, start, end, sensor=sensor, ordering=ordering, limit=limit)

    def particulate_mass_concentration_iter(self, start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None)  -> Iterator[ParticulateMassConcentrationReading]:
        return self._iter(ParticulateMassConcentrationReading, start, end, sensor=sensor, ordering=ordering)

    def particulate_mass_concentration(self,  start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None, limit: int = 100) -> list[ParticulateMassConcentrationReading]:
        return self._list(ParticulateMassConcentrationReading, start, end, sensor=sensor, ordering=ordering, limit=limit)

    def particulate_number_concentration_iter(self, start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None)  -> Iterator[ParticulateNumberConcentrationReading]:
        return self._iter(ParticulateNumberConcentrationReading, start, end, sensor=sensor, ordering=ordering)

    def particulate_number_concentration(self,  start: datetime | None = None, end: datetime | None = None, *, sensor: str | None = None, ordering: Ordering | None = None, limit: int = 100) -> list[ParticulateNumberConcentrationReading]:
        return self._list(ParticulateNumberConcentrationReading, start, end, sensor=sensor, ordering=ordering, limit=limit)

class LiveAccessor:
    selection: "Selection"

    def __init__(self, selection: "Selection") -> None:
        self.selection = selection

    def _stream[R: ReadingTypes](self, kind: type[R], *, sensor: str | None, reconnect: bool) -> LiveStream[R]:
        return LiveStream(self.selection.client, kind, _TYPE_URLS[kind], self.selection.location_ids, sensor=sensor, reconnect=reconnect)

    def air_temperature(self, *, sensor: str | None=None, reconnect: bool = True) -> LiveStream[AirTemperatureReading]:
        return self._stream(AirTemperatureReading, sensor=sensor, reconnect=reconnect)

    def humidity(self, *, sensor: str | None=None, reconnect: bool=True) -> LiveStream[HumidityReading]:
        return self._stream(HumidityReading, sensor=sensor, reconnect=reconnect)

    def noise_level(self, *, sensor: str | None=None, reconnect: bool=True) -> LiveStream[NoiseLevelReading]:
        return self._stream(NoiseLevelReading, sensor=sensor, reconnect=reconnect)

    def particulate_mass_concentration(self, *, sensor: str | None=None, reconnect: bool=True) -> LiveStream[ParticulateMassConcentrationReading]:
        return self._stream(ParticulateMassConcentrationReading, sensor=sensor, reconnect=reconnect)

    def particulate_number_concentration(self, *, sensor: str | None=None, reconnect: bool=True) -> LiveStream[ParticulateNumberConcentrationReading]:
        return self._stream(ParticulateNumberConcentrationReading, sensor=sensor, reconnect=reconnect)

class Selection():
    client: Client
    location_ids: frozenset[int] | None

    def __init__(self, client: Client, location_ids: frozenset[int] | None) -> None:
        self.client = client
        self.location_ids = location_ids
        self.history = HistoryAccessor(self)
        self.live = LiveAccessor(self)

    def __repr__(self) -> str:
        start = f"<Selection [{",".join(map(str, sorted(self.location_ids)))}]" if self.location_ids else "<Selection [all]"
        return start + " @ " + self.client.base_url + ">"


class Heinerbox(Selection):
    id: int

    def __init__(self, client: Client, id: int) -> None:
        self.id = id
        super().__init__(client, frozenset([id]))

    @cached_property
    def location(self) -> Location:
        return self.client.location(self.id)

    @classmethod
    def get(cls, id: int, client: Client | None = None) -> "Heinerbox":
        return (client or get_default_client()).box(id)

    @classmethod
    def get_many(cls, ids: Iterable[int], client: Client | None = None) -> "Heinerboxes":
        frozen_ids = frozenset(ids)
        if not frozen_ids:
            raise ValueError("'ids' must not be 'None' or empty")
        return (client or get_default_client()).boxes(frozen_ids)

    @classmethod
    def all(cls, client: Client | None = None) -> "Heinerboxes":
        return (client or get_default_client()).all()

    @classmethod
    def list(cls, client: Client | None = None) -> list["Heinerbox"]:
        return (client or get_default_client()).list_boxes()


class Heinerboxes(Selection):
    ids: frozenset[int] | None

    def __init__(self, client: Client, ids: frozenset[int] | None) -> None:
        self.ids = ids
        super().__init__(client, ids)

    def __iter__(self) -> Iterator[Heinerbox]:
        if self.ids:
            for id in self.ids:
                yield Heinerbox.get(id, self.client)
        else:
            for box in self.client._iter_boxes():
                yield box
