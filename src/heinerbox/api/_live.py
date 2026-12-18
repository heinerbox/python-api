import contextlib
import ssl
from collections.abc import AsyncGenerator, Generator
from typing import Any
from urllib.parse import urlencode

from heinerbox.api._client import Client, _location_param
from heinerbox.api.errors import (
    HeinerboxConnectionError,
    HeinerboxError,
    error_for_status,
)
from heinerbox.api.models import FeatureCollection, ReadingTypes, matches_sensor
from websockets.asyncio.client import connect
from websockets.client import process_exception as default_process_exception
from websockets.exceptions import ConnectionClosed, InvalidStatus


class LiveStream[R: ReadingTypes]:
    client: Client
    kind: type[R]
    url: str
    sensor: str | None
    reconnect: bool

    def __init__(self, client: Client, kind: type[R], path: str, location_ids: frozenset[int] | None, *, sensor: str | None = None, reconnect: bool = True) -> None:
        self.client = client
        self.kind = kind
        self.url = self.client.ws_url + path
        if location_ids:
            self.url += "?" + urlencode({"location": _location_param(location_ids)})
        self.sensor = sensor
        self.reconnect = reconnect

    def __repr__(self) -> str:
        return f"<LiveStream[{self.kind.__name__}] @ {self.url}>"

    def __aiter__(self) -> AsyncGenerator[R, None]:
        return self._iterate()

    def __await__(self) -> Generator[Any, None, R]:
        return self.first().__await__()

    async def first(self) -> R:
        async with contextlib.aclosing(self._iterate()) as readings:
            async for r in readings:
                return r

        raise HeinerboxConnectionError("Stream ended before a reading arrived")


    def _connect(self) -> connect:
        if self.url.startswith("wss://"):
            return connect(self.url, ssl=self.client.ssl_context, process_exception=_process_exception)
        else:
            return connect(self.url, process_exception=_process_exception)

    async def _iterate(self) -> AsyncGenerator[R, None]:
        try:
            if self.reconnect:
                async for ws in self._connect():
                    try:
                        async for message in ws:
                            for r in self._parse(message):
                                yield r
                    except ConnectionClosed as e:
                        if (err := _close_error(e)) is not None:
                            raise err from e
                    finally:
                        await ws.close()

            else:
                async with self._connect() as ws:
                    try:
                        async for message in ws:
                            for r in self._parse(message):
                                yield r
                    except ConnectionClosed as e:
                        raise (_close_error(e) or HeinerboxConnectionError(str(e))) from e

        except InvalidStatus as e:
            body = bytes(e.response.body).decode(errors="replace")
            raise error_for_status(e.response.status_code, body) from e

        except OSError as e:
            raise HeinerboxConnectionError(str(e)) from e


    def _parse(self, message: str | bytes) -> list[R]:
        batch = FeatureCollection[self.kind].model_validate_json(message).features
        sensor = self.sensor
        if sensor is not None:
            batch = filter(lambda reading: matches_sensor(reading, sensor), batch)
        return list(batch)


def _close_error(exc: ConnectionClosed) -> HeinerboxError | None:
    """The error for a fatal close (code 4400–4499), or None if reconnecting may help."""
    code = exc.rcvd.code if exc.rcvd else None
    if code is not None and exc.rcvd is not None and 4400 <= code < 4500:
        return error_for_status(code - 4000, exc.rcvd.reason)
    return None

def _process_exception(exc: Exception) -> Exception | None:
    """Like websockets' default, but TLS errors are fatal instead of retried forever."""
    return exc if isinstance(exc, ssl.SSLError) else default_process_exception(exc)
