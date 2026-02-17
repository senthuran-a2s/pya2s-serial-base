class TextCodec:
    """Encodes commands for SerialCommands firmware (space-delimited, newline-terminated)."""

    def __init__(self, delimiter: str = " ", eof: bytes = b"\n"):
        self.delimiter = delimiter
        self.eof = eof

    def encode(self, *args) -> bytes:
        command = self.delimiter.join(str(a) for a in args)
        return command.encode("utf-8") + self.eof
