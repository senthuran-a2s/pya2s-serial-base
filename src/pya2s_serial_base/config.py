from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

_DEFAULT_CONFIG_NAME = "config.toml"
_PACKAGE_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class SerialConfig:
    port: str = "COM1"
    baudrate: int = 115200
    timeout: float = 1.0
    boot_delay: float = 2.0


@dataclass(frozen=True)
class LoggerConfig:
    level: str = "DEBUG"


@dataclass(frozen=True)
class AppConfig:
    serial: SerialConfig = field(default_factory=SerialConfig)
    logger: LoggerConfig = field(default_factory=LoggerConfig)


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load configuration from a TOML file.

    Search order when *path* is None:
      1. ./config.toml  (current working directory)
      2. <package>/config.toml  (default shipped with the package)
    """
    if path is None:
        local = Path.cwd() / _DEFAULT_CONFIG_NAME
        if local.exists():
            path = local
        else:
            path = _PACKAGE_DIR / _DEFAULT_CONFIG_NAME

    path = Path(path)
    with path.open("rb") as f:
        raw = tomllib.load(f)

    serial_raw = raw.get("serial", {})
    logger_raw = raw.get("logger", {})

    return AppConfig(
        serial=SerialConfig(**serial_raw),
        logger=LoggerConfig(**logger_raw),
    )
