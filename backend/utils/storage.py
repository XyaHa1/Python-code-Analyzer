"""Хранение отчетов в JSON файлах."""

import json
import uuid
from pathlib import Path
from typing import Dict, Any
from loguru import logger

REPORTS_DIR = Path("artifacts") / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def save_report(result: Dict[str, Any]) -> str:
    """Сохраняет отчет, возвращает ID."""
    report_id = str(uuid.uuid4())[:8]
    report_path = REPORTS_DIR / f"{report_id}.json"

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    logger.info(f"💾 Отчет сохранен: {report_id}")
    return report_id


def load_report(report_id: str) -> Dict[str, Any]:
    """Загружает отчет по ID."""
    report_path = REPORTS_DIR / f"{report_id}.json"
    if not report_path.exists():
        raise FileNotFoundError(f"Отчет {report_id} не найден")

    with open(report_path, "r", encoding="utf-8") as f:
        return json.load(f)
