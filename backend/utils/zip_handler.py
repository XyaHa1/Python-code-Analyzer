"""Обработка ZIP архивов с кодом."""
import zipfile
import tempfile
from pathlib import Path
from loguru import logger
from typing import Optional

def extract_zip_to_temp(zip_file) -> str:
    """
    Распаковывает ZIP в временную директорию.

    Args:
        zip_file: UploadFile из FastAPI

    Returns:
        str: путь к temp директории с кодом

    Автоочистка: директория удаляется при завершении Python процесса
    """
    temp_dir = tempfile.mkdtemp(prefix="code_assess_")

    with zipfile.ZipFile(zip_file.file) as zf:
        zf.extractall(temp_dir)

    py_files = Path(temp_dir).rglob("*.py")
    logger.info(f"📦 Распаковано: {len(list(py_files))} .py файлов")

    return temp_dir

def read_main_py(temp_dir: str) -> Optional[str]:
    """Читает main.py или первый .py файл."""
    paths = [
        Path(temp_dir) / "main.py",
        next(Path(temp_dir).rglob("*.py"), None)
    ]

    for path in paths:
        if path and path.exists():
            code = path.read_text(encoding="utf-8")
            logger.info(f"📄 Читаем: {path.name} ({len(code)} символов)")
            return code

    logger.warning("⚠️ .py файлы не найдены")
    return None
