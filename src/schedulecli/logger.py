"""Модуль настройки логирования в консоль и файл."""

import logging
from pathlib import Path


def setup_logging(
    verbose: bool = False,
    log_file: Path | str = Path("data/app.log"),
) -> logging.Logger:
    """Настраивает логгер приложения с выводом в консоль и файл (режим 'a')."""
    logger = logging.getLogger("schedulecli")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if verbose else logging.INFO)
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
