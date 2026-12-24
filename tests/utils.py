from pathlib import Path

from heinerbox.api._client import DEFAULT_BASE_URL

LOCALHOST = "127.0.0.1"
HTTP_MOCK_URL = DEFAULT_BASE_URL + "/api/v1/"

def get_data_path(filename: str | Path) -> Path:
    return Path(__file__).parent / "data" / filename

def read_data_file(filename: str | Path) -> str:
    return get_data_path(filename).read_text(encoding="utf-8")
