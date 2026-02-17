from __future__ import annotations

import json

from .datamap import DataMap
from .exceptions import FirmwareError


class FirmwareResponse:
    """Parsed JSON response from the bench firmware.

    Expected JSON structure:
        {
            "cmd": "command arg1 arg2",
            "DATA": { ... },
            "DEBUG": { "args": N, "args_max": 10, "mem": "used/capacity" },
            "error_message": null | "error string"
        }
    """

    def __init__(self, cmd: str, data: dict, debug: dict, error_message: str | None):
        self.cmd = cmd
        self.data = DataMap(data)
        self.debug = DataMap(debug)
        self.error_message = error_message
        self.elapsed: float = 0.0

    @property
    def has_error(self) -> bool:
        return self.error_message is not None

    def raise_on_error(self) -> None:
        if self.has_error:
            raise FirmwareError(self.error_message, self.cmd)

    @classmethod
    def from_json(cls, raw: str) -> FirmwareResponse:
        parsed = json.loads(raw)
        return cls(
            cmd=parsed.get("cmd", ""),
            data=parsed.get("DATA", {}),
            debug=parsed.get("DEBUG", {}),
            error_message=parsed.get("error_message"),
        )

    def __repr__(self) -> str:
        return (
            f"FirmwareResponse(cmd={self.cmd!r}, data={self.data}, "
            f"debug={self.debug}, error={self.error_message!r})"
        )
