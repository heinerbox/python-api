import ssl
from collections.abc import Iterator, Sequence
from datetime import datetime
from typing import TYPE_CHECKING

import certifi
import httpx
from heinerbox.api.errors import error_for_status
from heinerbox.api.models import FeatureCollection, Location
from httpx import QueryParams
from pydantic import BaseModel

if TYPE_CHECKING:  # avoids the import cycle with _selection.py at runtime
    from ._selection import Heinerbox, Heinerboxes

DEFAULT_BASE_URL = "https://api.heinerbox.tu-darmstadt.de"

type Ordering = str | Sequence[str]

class Client():
    base_url: str
    ws_url: str
    ssl_context: ssl.SSLContext
    _http: httpx.Client
    _external_http: bool

    def __init__(self, base_url: str | None = None, ws_url: str | None=None, timeout: float=30.0, http_client: httpx.Client | None=None) -> None:
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip('/')
        self.ws_url = (ws_url or f"ws{self.base_url.removeprefix("http")}").rstrip('/').removesuffix("/ws/v1") + "/ws/v1/"
        self._http = http_client or httpx.Client(base_url=f"{self.base_url}/api/v1/", timeout=timeout, headers={"Accept": "application/json"})
        self._external_http = http_client is not None
        self.ssl_context = ssl.create_default_context(cafile=certifi.where())

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def close(self):
        if not self._external_http and self._http:
            self._http.close()

    def _get(self, url: str, params: QueryParams | None=None) -> bytes:
        response = self._http.get(url, params=params)
        if response.is_error:
            raise error_for_status(response.status_code, response.text)

        return response.content

    def _paginate[F: BaseModel](self, path: str, params: QueryParams, model: type[F]) -> Iterator[F]:
        url: str | None = path
        query: QueryParams | None = params
        while url:
            page = FeatureCollection[model].model_validate_json(self._get(url, query))
            yield from page.features
            url, query = page.next, None


    def location(self, id: int) -> Location:
        return Location.model_validate_json(self._get(f"locations/{id}/"))

    def box(self, id: int) -> "Heinerbox":
        from ._selection import Heinerbox
        return Heinerbox(self, id)

    def boxes(self, ids: frozenset[int]) -> "Heinerboxes":
        from ._selection import Heinerboxes
        return Heinerboxes(self, frozenset(ids))

    def all(self) -> "Heinerboxes":
        from ._selection import Heinerboxes
        return Heinerboxes(self, None)

    def _iter_boxes(self) -> Iterator["Heinerbox"]:
        locations = self._paginate("locations/", _build_rest_params(None, None, None, None), Location)

        def loc_to_box(loc: Location) -> "Heinerbox":
            from ._selection import Heinerbox
            box = Heinerbox(self, loc.location_id)
            box.location = loc
            return box

        return map(loc_to_box, locations)

    def list_boxes(self) -> list["Heinerbox"]:
        return list(self._iter_boxes())


def _location_param(location_ids: frozenset[int] | None) -> str | None:
    return ",".join(map(str, sorted(location_ids))) if location_ids else None

def _ordering_param(ordering: Ordering | None) -> str | None:
    if ordering is None:
        return None

    if isinstance(ordering, str):
        if len(ordering) == 0:
            raise ValueError("Received empty ordering")
        return ordering

    stripped = list(map(lambda s: s.strip(), ordering))
    if not all(isinstance(item, str) and len(item) > 0 for item in stripped):
        raise ValueError("Invalid ordering term")

    return ",".join(stripped)

def _build_rest_params(location_ids: frozenset[int] | None, start: datetime | None, end: datetime | None, ordering: Ordering | None, page_size: int = 500) -> QueryParams:
    for dt in [start, end]:
        if not dt:
            continue
        if dt.tzinfo is None or dt.utcoffset() is None:
            raise ValueError("Timezone information missing")

    params = {
        "location": _location_param(location_ids),
        "from": start.isoformat() if start else None,
        "until": end.isoformat() if end else None,
        "ordering": _ordering_param(ordering),
        "limit": str(page_size)        
    }

    return QueryParams({k: v for k, v in params.items() if v})
