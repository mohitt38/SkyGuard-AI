"""Domain exceptions mapped to HTTP statuses in the API layer."""

from __future__ import annotations


class SkyguardError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class DuplicateObservationError(SkyguardError):
    def __init__(self, station_id: str, timestamp: str) -> None:
        super().__init__(
            f"Duplicate observation for {station_id} at {timestamp}",
            status_code=409,
        )


class ReplayBusyError(SkyguardError):
    def __init__(self) -> None:
        super().__init__("A replay is already running", status_code=409)


class NotFoundError(SkyguardError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=404)


class CsvError(SkyguardError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=400)
