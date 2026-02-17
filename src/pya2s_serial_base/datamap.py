from __future__ import annotations


class DataValue:
    """Wrapper around a single JSON value with automatic type conversions."""

    __slots__ = ("_raw",)

    def __init__(self, raw):
        self._raw = raw

    @property
    def raw(self):
        return self._raw

    @property
    def as_int(self) -> int:
        return int(self._raw)

    @property
    def as_float(self) -> float:
        return float(self._raw)

    @property
    def as_str(self) -> str:
        return str(self._raw)

    @property
    def as_bool(self) -> bool:
        return bool(self._raw)

    @property
    def as_bytes(self) -> bytes:
        return str(self._raw).encode("utf-8")

    def __int__(self) -> int:
        return self.as_int

    def __float__(self) -> float:
        return self.as_float

    def __bool__(self) -> bool:
        return self.as_bool

    def __str__(self) -> str:
        return self.as_str

    def __eq__(self, other) -> bool:
        if isinstance(other, DataValue):
            return self._raw == other._raw
        return self._raw == other

    def __repr__(self) -> str:
        return f"DataValue({self._raw!r})"


class DataMap:
    """Dict wrapper providing attribute access and DataValue conversions."""

    __slots__ = ("_data",)

    def __init__(self, data: dict):
        self._data = data

    def _wrap(self, value):
        if isinstance(value, dict):
            return DataMap(value)
        return DataValue(value)

    def __getattr__(self, name: str):
        try:
            return self._wrap(self._data[name])
        except KeyError:
            raise AttributeError(f"No field '{name}'") from None

    def __getitem__(self, key: str):
        return self._wrap(self._data[key])

    def __contains__(self, key: str) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return iter(self._data)

    def keys(self):
        return self._data.keys()

    def values(self):
        return (self._wrap(v) for v in self._data.values())

    def items(self):
        return ((k, self._wrap(v)) for k, v in self._data.items())

    def to_dict(self) -> dict:
        return self._data

    def __repr__(self) -> str:
        return f"DataMap({self._data!r})"
