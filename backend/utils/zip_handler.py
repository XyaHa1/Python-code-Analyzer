"""Обработка ZIP архивов с кодом."""

import zipfile
import tempfile
from pathlib import Path
from typing import Optional, Tuple, List
import shutil

from loguru import logger

from backend.utils.test_runner import run_tests_with_coverage


def extract_zip_to_temp(
    zip_file, max_files: int = 1000, max_depth: int = 5, max_size_mb: int = 50
) -> str:
    """
    БЕЗОПАСНО распаковывает ZIP с лимитами против бомб.

    Args:
        max_files: макс. файлов (1000)
        max_depth: макс. глубина вложенности (5)
        max_size_mb: макс. размер распакованных данных (50MB)
    """
    temp_dir = tempfile.mkdtemp(prefix="code_assess_")
    total_size = 0
    extracted_count = 0

    try:
        with zipfile.ZipFile(zip_file.file) as zf:
            # Проверяем целостность архива
            badfile = zf.testzip()
            if badfile:
                raise ValueError(f"Архив повреждён: {badfile}")

            for info in zf.infolist():
                # 1. Path traversal защита
                if ".." in info.filename or info.filename.startswith("/"):
                    logger.warning(f"🚫 Path traversal: {info.filename}")
                    continue

                # 2. Глубина вложенности
                depth = info.filename.count("/")
                if depth > max_depth:
                    logger.warning(
                        f"🚫 Слишком глубокая вложенность: "
                        f"{info.filename} (глубина {depth})"
                    )
                    continue

                # 3. Только .py файлы (или тестовые)
                if not info.filename.endswith((".py", "/")):
                    logger.debug(f"⏭️ Пропуск не-Python: {info.filename}")
                    continue

                # 4. Размер файла
                if info.file_size > 10 * 1024 * 1024:  # 10MB на файл
                    logger.warning(f"🚫 Файл слишком большой: {info.filename}")
                    continue

                total_size += info.file_size

                # 5. Общий лимит размера
                if total_size > max_size_mb * 1024 * 1024:
                    raise ValueError(
                        f"ZIP слишком большой: "
                        f"{total_size / 1024 / 1024:.1f}MB"
                    )

                # 6. Безопасное извлечение одного файла
                safe_path = Path(temp_dir) / info.filename
                safe_path.parent.mkdir(parents=True, exist_ok=True)
                zf.extract(info, temp_dir)
                extracted_count += 1

                if extracted_count > max_files:
                    raise ValueError(
                        f"Слишком много файлов: {extracted_count}")

        py_files = list(Path(temp_dir).rglob("*.py"))
        logger.info(f"📦 Безопасно распаковано: {len(py_files)} .py файлов")
        return temp_dir

    except zipfile.BadZipFile:
        raise ValueError("Некорректный ZIP архив")
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise ValueError(f"Ошибка распаковки: {e}")


def read_main_py(temp_dir: str) -> Optional[str]:
    """
    Читает main.py или первый .py файл.

    Используется как «основной» код для
    статического анализа (PEP8, сложность и т.п.).
    """
    paths: List[Path] = [
        Path(temp_dir) / "main.py",
        next(Path(temp_dir).rglob("*.py"), None),
    ]

    for path in paths:
        if path and path.exists():
            code = path.read_text(encoding="utf-8")
            logger.info(f"📄 Читаем: {path.name} ({len(code)} символов)")
            return code

    logger.warning("⚠️ .py файлы не найдены")
    return None


def read_all_code(temp_dir: str) -> str:
    """
    Собирает весь .py-код из распакованной директории в одну строку.

    Это удобно, если ты хочешь анализировать весь проект целиком,
    а не только один файл main.py.
    """
    parts = []
    for path in Path(temp_dir).rglob("*.py"):
        try:
            text = path.read_text(encoding="utf-8")
            parts.append(text)
        except Exception as e:
            logger.warning(f"Не удалось прочитать {path}: {e}")
    code = "\n\n".join(parts)
    logger.info(f"🧾 Общий размер кода: {len(code)} символов")
    return code


def prepare_project_for_analysis(zip_file) -> Tuple[str, str, Optional[int]]:
    """
    Высокоуровневая функция:

    1. Распаковывает архив во временную директорию.
    2. Запускает тесты под coverage в этой директории.
    3. Читает весь .py-код.

    Returns:
        (temp_dir, code, tests_exit_code)
        - temp_dir: путь к распакованному проекту (для analyze_coverage)
        - code: конкатенация всего .py-кода (для analyze_all)
        - tests_exit_code: код возврата pytest
        (0 — тесты прошли, None— не запускались)
    """
    temp_dir = extract_zip_to_temp(zip_file)

    # Запускаем тесты под coverage
    # (если coverage/pytest нет — вернётся None, .coverage не появится)
    tests_exit_code = run_tests_with_coverage(temp_dir)

    # Собираем весь код
    code = read_all_code(temp_dir)

    return temp_dir, code, tests_exit_code
