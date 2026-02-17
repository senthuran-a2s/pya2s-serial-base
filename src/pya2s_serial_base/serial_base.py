import os
import sys
import time
from datetime import datetime
from pathlib import Path

import serial
from serial.serialutil import SerialException
from loguru import logger

from .codec import TextCodec
from .config import AppConfig, load_config
from .exceptions import SerialReceiveTimeoutError
from .response import FirmwareResponse


class SingletonMeta(type):
    _instances: dict = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class SerialBase(metaclass=SingletonMeta):
    _logger_initialized = False

    @classmethod
    def setup_logger(cls, level: str = "DEBUG") -> None:
        if not cls._logger_initialized:
            current_date = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_dir = "serial_logs"
            os.makedirs(log_dir, exist_ok=True)
            log_path = os.path.join(log_dir, f"{current_date}.log")

            logger.remove()
            logger.add(
                log_path,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
                rotation="1 MB",
                level=level,
            )
            cls._logger_initialized = True

    def __init__(
        self,
        config_path: str | Path | None = None,
        codec: TextCodec | None = None,
    ):
        config: AppConfig = load_config(config_path)

        try:
            self.setup_logger(level=config.logger.level)
            self._serial = serial.Serial(
                port=config.serial.port,
                baudrate=config.serial.baudrate,
                timeout=config.serial.timeout,
            )
            self._codec = codec or TextCodec()
            if config.serial.boot_delay > 0:
                logger.info(f"Waiting {config.serial.boot_delay}s for device boot...")
                time.sleep(config.serial.boot_delay)
                self._serial.reset_input_buffer()
        except SerialException as e:
            logger.error(f"Failed to open port {config.serial.port}: {e}")
            print(f"Failed to open port {config.serial.port}")
            print(f"Error: {e}")
            sys.exit(1)

    @classmethod
    def get_instance(cls):
        if cls not in SingletonMeta._instances:
            raise RuntimeError("SerialBase has not been initialized yet")
        return SingletonMeta._instances[cls]

    def send(self, *args) -> str:
        command = self._codec.encode(*args)
        self._serial.write(command)
        logger.info(f"Sent command -> {command}")
        return command.decode("utf-8").rstrip("\n")

    def recv(self) -> FirmwareResponse:
        frame = self._serial.read_until(self._codec.eof)
        logger.debug(f"Raw frame -> {frame}")

        if not frame.endswith(self._codec.eof):
            raise SerialReceiveTimeoutError

        raw = frame.decode("utf-8").strip()
        response = FirmwareResponse.from_json(raw)
        logger.info(f"Received -> {response}")
        return response

    def send_command(self, *args) -> FirmwareResponse:
        self.send(*args)
        t0 = time.perf_counter()
        response = self.recv()
        response.elapsed = time.perf_counter() - t0
        logger.info(f"Response time: {response.elapsed:.3f}s")
        response.raise_on_error()
        return response

    def reset_input_buffer(self) -> None:
        self._serial.reset_input_buffer()

    def reset(self) -> None:
        self._serial.close()
        self._serial.open()

    def close(self) -> None:
        self._serial.close()
