class SerialReceiveTimeoutError(Exception):
    """Raised when no complete frame is received before timeout."""

    def __init__(self, message="Serial receive timeout: no complete frame received"):
        super().__init__(message)


class FirmwareError(Exception):
    """Raised when the firmware returns an error in error_message field."""

    def __init__(self, message: str, cmd: str | None = None):
        self.firmware_message = message
        self.cmd = cmd
        detail = f"[{cmd}] {message}" if cmd else message
        super().__init__(detail)
