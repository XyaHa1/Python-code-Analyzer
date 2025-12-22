"""Цветное продакшен-логгирование через loguru."""

from loguru import logger
from pathlib import Path
import sys
import os


def init_logger() -> None:
    """Инициализация цветного логгера."""
    logger.add(
        sys.stdout,  # ✅ Работает!
        colorize=True,
        format="<green>{time:HH:mm:ss}</green> "
               "| <level>{level: <8}</level> "
               "| <cyan>{name}</cyan>:<cyan>{function}"
               "</cyan>:<cyan>{line}</cyan> "
               "- <level>{message}</level>",
        level="DEBUG" if os.getenv("DEBUG", "0") == "1" else "INFO",
    )

    # Файл логов
    log_dir = Path("artifacts") / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    logger.add(
        log_dir / "app_{time:YYYY-MM-DD}.log",
        rotation="1 day",
        retention="7 days",
        level="INFO",
        colorize=False,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}\n{extra}",
    )

    logger.info("📝 Логгер инициализирован")
