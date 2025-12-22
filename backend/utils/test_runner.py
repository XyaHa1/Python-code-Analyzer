import subprocess
from pathlib import Path
from typing import Optional
from loguru import logger


def run_tests_with_coverage(code_dir: str) -> Optional[int]:
    """
    Запускает pytest под coverage в указанной директории.

    1. coverage run -m pytest
    2. Возвращает код выхода pytest (0 если всё ок, >0 если упали тесты).
       Даже если тесты упали, .coverage всё равно пригодится для метрики.

    Если coverage или pytest не найдены,
    пишет предупреждение и возвращает None.
    """
    workdir = Path(code_dir)
    try:
        logger.info(f"▶️ Запуск тестов под coverage в {workdir}")
        result = subprocess.run(
            ["coverage", "run", "-m", "pytest"],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=300,  # 5 минут на тесты
        )
        logger.info(f"coverage+pytest завершились с кодом {result.returncode}")
        if result.stdout:
            logger.debug(result.stdout)
        if result.stderr:
            logger.debug(result.stderr)
        return result.returncode
    except FileNotFoundError as e:
        logger.warning(f"⚠️ coverage или pytest не найдены: {e}")
        return None
    except subprocess.TimeoutExpired:
        logger.warning("⏱️ coverage+pytest превысили лимит времени")
        return None
    except Exception as e:
        logger.warning(f"❌ ошибка при запуске coverage+pytest: {e}")
        return None
