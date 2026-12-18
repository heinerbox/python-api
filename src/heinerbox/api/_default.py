import httpx
from heinerbox.api._client import Client

_client: Client | None = None

def get_default_client() -> Client:
    global _client
    if not _client:
        _client = Client()

    return _client

def configure(base_url: str | None = None, ws_url: str | None=None, timeout: float=30.0, http_client: httpx.Client | None=None) -> Client:
    global _client
    if _client:
        _client.close()
    
    _client = Client(base_url, ws_url, timeout, http_client)

    return _client
