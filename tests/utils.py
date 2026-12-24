

from pathlib import Path

LOCALHOST = "127.0.0.1"

def get_data_path(filename: str | Path) -> Path:
    return Path(__file__).parent / "data" / filename

def read_data_file(filename: str | Path) -> str:
    return get_data_path(filename).read_text(encoding="utf-8")
