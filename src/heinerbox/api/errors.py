

class HeinerboxError(Exception):
    """Base class of every error the Heinerbox library raises."""
    pass

class HeinerboxHTTPError(HeinerboxError):
    """The server rejected a request (REST) or a handshake/connection (websocket)."""

    def __init__(self, status: int, detail: str = "") -> None:
        super().__init__(f"HTTP {status}: {detail}" if detail else f"HTTP {status}")
        self.status = status
        self.detail = detail

class InvalidRequestError(HeinerboxHTTPError):
    """An invalid request or websocket close (code 400)"""

    def __init__(self, detail: str = "") -> None:
        super().__init__(400, detail)

class NotFoundError(HeinerboxHTTPError):
    """A resource was not found (code 404)"""

    def __init__(self, detail: str = "") -> None:
        super().__init__(404, detail)

class HeinerboxConnectionError(HeinerboxError):
    """The live connection could not be opened, or was lost while reconnect=False."""

def error_for_status(status: int, detail: str = "") -> HeinerboxHTTPError:
    if status == 400:
        return InvalidRequestError(detail)
    if status == 404:
        return NotFoundError(detail)

    return HeinerboxHTTPError(status, detail)
