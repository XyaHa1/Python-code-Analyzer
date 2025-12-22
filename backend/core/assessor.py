"""Главный анализатор - собирает все метрики."""

from loguru import logger
from .metrics import analyze_all
from typing import Dict


class CodeAssessor:
    """Простой анализатор кода."""

    def __init__(self):
        logger.info("🔧 CodeAssessor инициализирован")

    def assess(self, code: str, code_dir: str = ".") -> Dict:
        """Запуск всех метрик."""
        logger.info("🚀 Начинаем анализ кода...")
        result = analyze_all(code, code_dir)
        logger.success(f"✅ Анализ завершен: {result['final_score']}/10")
        return result
