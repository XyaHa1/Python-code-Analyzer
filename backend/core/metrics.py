"""Все 6 метрик качества кода в 1 файле для Code Quality Assessment Tool.

Вес метрик (сумма = 10.0):
- PEP8: 3.0
- Complexity: 2.0
- Docstrings: 1.5
- Coverage: 2.0
- Duplicates: 1.0
- Readability: 1.5

Формула итоговой оценки: Σ(score_i × weight_i) / 10.0
"""

import ast
import re
import tempfile
import subprocess
import os
from pathlib import Path
from typing import Dict, Any
from loguru import logger


def _run_flake8_on_string(code_string: str) -> int:
    """
    Внутренняя утилита: запускает flake8 на строке кода через временный файл.

    Алгоритм:
    1. Создает temp.py с кодом.
    2. Запускает: flake8 --select=E,W,F (критические PEP8 ошибки).
    3. Считает непустые строки вывода (= проблемы).
    4. Удаляет временный файл.

    Args:
        code_string: Python код для анализа.

    Returns:
        int: Количество PEP8‑проблем.

    Raises:
        FileNotFoundError: flake8 не установлен.
        TimeoutError: flake8 завис (>10с).
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code_string)
        temp_filename = f.name

    try:
        result = subprocess.run(
            ["flake8", "--select=E,W,F", temp_filename],
            capture_output=True,
            text=True,
            timeout=10,
        )
        output_lines = result.stdout.strip().split("\n")
        issue_count = len([line for line in output_lines if line])
        return issue_count
    finally:
        os.remove(temp_filename)


def analyze_pep8(code: str) -> Dict[str, float]:
    """
    Метрика 1: PEP8 анализ через flake8 (ВЕС: 3.0).

    Формула:
        score = max(0, 10 - issues × 0.5)
        Пример: 4 проблемы → 8.0/10

    Args:
        code: Python код.

    Returns:
        Dict с ключами:
            - score: оценка 0–10.
            - issues: количество PEP8‑ошибок.
            - weight: 3.0 (вклад в итог).

    Логи:
        🟡 PEP8 (flake8): 2 проблем → 9.0/10.
        🔴 PEP8: flake8 не найден.
    """
    try:
        issues_count = _run_flake8_on_string(code)
        score = max(0.0, 10.0 - issues_count * 0.5)
        logger.info(f"🟡 PEP8 (flake8): {issues_count} проблем → {score:.1f}/10")
        return {"score": score, "issues": issues_count, "weight": 3.0}
    except FileNotFoundError:
        logger.error("🔴 PEP8: flake8 не найден")
        # flake8 нет → считаем, что метрику посчитать не удалось, score = 0
        return {"score": 0.0, "issues": 0, "weight": 3.0}
    except Exception as e:
        logger.warning(f"🔴 PEP8: ошибка - {e}")
        return {"score": 0.0, "issues": 0, "weight": 3.0}


def analyze_complexity(code: str) -> Dict[str, float]:
    """
    Метрика 2: Цикломатическая сложность McCabe через AST (ВЕС: 2.0).

    Алгоритм CC:
        complexity = 1
        + кол-во if/while/for/try
        + (кол-во булевых операндов - 1)
        + кол-во except.

    Формула оценки:
        max_cc ≤ 10 → 10/10
        иначе score = max(0, 10 - (max_cc - 10) × 0.5)

    Args:
        code: Python код.

    Returns:
        Dict:
            - score: оценка 0–10.
            - max_cc: максимальная CC среди функций (если удалось посчитать).
            - weight: 2.0.

    Логи:
        🔄 Сложность: max_cc=3 → 10.0/10.
    """

    def calculate_cc(node: ast.AST) -> int:
        """Вычисляет цикломатическую сложность для одной функции."""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += max(len(child.values) - 1, 0)
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
        return complexity

    try:
        tree = ast.parse(code)
        complexities = [
            calculate_cc(node)
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        max_cc = max(complexities) if complexities else 1
        score = 10.0 if max_cc <= 10 else max(0.0, 10.0 - (max_cc - 10) * 0.5)
        logger.info(f"🔄 Сложность кода: max_cc={max_cc} → {score:.1f}/10")
        return {"score": score, "max_cc": max_cc, "weight": 2.0}
    except SyntaxError as e:
        logger.warning(f"🔴 Сложность: синтаксическая ошибка - {e}")
        # не смогли распарсить код → считаем, что оценка 0, max_cc не сообщаем
        return {"score": 0.0, "weight": 2.0}
    except Exception as e:
        logger.warning(f"🔴 Сложность: ошибка анализа - {e}")
        return {"score": 0.0, "weight": 2.0}


def analyze_docstrings(code: str) -> Dict[str, float]:
    """
    Метрика 3: Процент функций с docstring (ВЕС: 1.5).

    Алгоритм:
        functions = count(FunctionDef | AsyncFunctionDef)
        docs = count(с ast.get_docstring())
        score = min(10, (docs / functions) × 10).

    Args:
        code: Python код.

    Returns:
        Dict:
            - score: оценка 0–10.
            - docs: количество функций с docstring.
            - funcs: всего функций.
            - weight: 1.5.

    Логи:
        📝 Docstring: 4/5 → 8.0/10.
    """
    try:
        tree = ast.parse(code)
        functions = [
            node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        documented = [func for func in functions if ast.get_docstring(func)]
        score = min(10.0, (len(documented) / max(len(functions), 1)) * 10.0)
        logger.info(
            f"📝 Docstring: {len(documented)}/{len(functions)} → {score:.1f}/10"
        )
        return {
            "score": score,
            "docs": len(documented),
            "funcs": len(functions),
            "weight": 1.5,
        }
    except Exception as e:
        logger.warning(f"🔴 Docstring: ошибка - {e}")
        return {"score": 0.0, "docs": 0, "funcs": 0, "weight": 1.5}


def analyze_coverage(code_dir: str = ".") -> Dict[str, float]:
    """
    Метрика 4: Покрытие тестами из .coverage файла (ВЕС: 2.0).

    Предусловие: перед запуском должен быть выполнен
        coverage run -m pytest
    или аналогичный сценарий, создающий .coverage.

    Алгоритм:
        1. Проверяет наличие .coverage в code_dir.
        2. Запускает: coverage report --format=total.
        3. Парсит строку "TOTAL ... 85.00%".
        4. score = min(10, percent / 10).

    Args:
        code_dir: директория с .coverage.

    Returns:
        Dict:
            - score: оценка 0–10.
            - percent: процент покрытия.
            - weight: 2.0.

    Логи:
        🧪 Покрытие: 85.0% → 8.5/10.
        🟡 Покрытие: .coverage файл не найден.
    """
    try:
        coverage_file = Path(code_dir) / ".coverage"
        test_files = list(Path(code_dir).glob("test_*.py")) + list(
            Path(code_dir).glob("*_test.py")
        )

        if not coverage_file.exists():
            logger.warning(
                f"🟡 Покрытие: .coverage файл не найден ({len(test_files)} тестов)"
            )
            return {"score": 0.0, "percent": 0.0, "weight": 2.0}

        result = subprocess.run(
            ["coverage", "report", "--format=total", "--precision=2"],
            cwd=code_dir,
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode == 0:
            lines = result.stdout.strip().split("\n")
            total_line = [line for line in lines if line.startswith("TOTAL")]
            if total_line:
                parts = total_line[0].split()
                percent = float(parts[-1].rstrip("%"))
                score = min(10.0, percent / 10.0)
                logger.info(f"🧪 Покрытие: {percent:.1f}% → {score:.1f}/10")
                return {"score": score, "percent": percent, "weight": 2.0}

        logger.warning("🟡 Покрытие: отчет не найден")
        return {"score": 0.0, "percent": 0.0, "weight": 2.0}
    except FileNotFoundError:
        logger.error("🔴 Покрытие: coverage не найден")
        return {"score": 0.0, "percent": 0.0, "weight": 2.0}
    except Exception as e:
        logger.warning(f"🔴 Покрытие: ошибка - {e}")
        return {"score": 0.0, "percent": 0.0, "weight": 2.0}


def analyze_duplicates(code: str) -> Dict[str, float]:
    """
    Метрика 5: Дубликаты (3+ одинаковые строки подряд) (ВЕС: 1.0).

    Алгоритм:
        lines = [line.strip() for line in code if line.strip()]
        duplicates = count(i, где lines[i:i+3] равны)
        score = max(0, 10 - duplicates × 2).

    Args:
        code: Python код.

    Returns:
        Dict:
            - score: оценка 0–10.
            - count: число блоков по 3 одинаковые строки.
            - weight: 1.0.

    Логи:
        🔍 Дубликаты: 2 → 6.0/10.
    """
    lines = [line.strip() for line in code.split("\n") if line.strip()]
    duplicates = sum(
        1
        for i in range(len(lines) - 2)
        if lines[i] == lines[i + 1] == lines[i + 2]
    )
    score = max(0.0, 10.0 - duplicates * 2.0)
    logger.info(f"🔍 Дубликаты: {duplicates} → {score:.1f}/10")
    return {"score": score, "count": duplicates, "weight": 1.0}


def analyze_readability(code: str) -> Dict[str, float]:
    """
    Метрика 6: Читаемость (длина строк + TODO) (ВЕС: 1.5).

    Проверки:
        - строки > 88 символов (PEP8).
        - TODO/FIXME комментарии.
        - score = max(0, 10 - long×0.3 - todo×0.2).

    Args:
        code: Python код.

    Returns:
        Dict:
            - score: оценка 0–10.
            - long_lines: количество строк > 88 символов.
            - todos: число TODO/FIXME.
            - weight: 1.5.

    Логи:
        📖 Читаемость: 2 длинных, 1 TODO → 9.1/10.
    """
    lines = code.split("\n")
    long_lines = sum(1 for line in lines if len(line) > 88)
    todo_pattern = re.compile(r"\b(TODO|FIXME)\b", re.IGNORECASE)
    todos = sum(1 for line in lines if todo_pattern.search(line))
    score = max(0.0, 10.0 - (long_lines * 0.3) - (todos * 0.2))
    logger.info(
        f"📖 Читаемость: {long_lines} длинных, {todos} TODO → {score:.1f}/10"
    )
    return {
        "score": score,
        "long_lines": long_lines,
        "todos": todos,
        "weight": 1.5,
    }


def analyze_all(code: str, code_dir: str = ".") -> Dict[str, Any]:
    """
    ГЛАВНАЯ ФУНКЦИЯ: все 6 метрик → взвешенная итоговая оценка.

    Порядок метрик:
        1. PEP8 (3.0)
        2. Complexity (2.0)
        3. Docstrings (1.5)
        4. Coverage (2.0)
        5. Duplicates (1.0)
        6. Readability (1.5)
        --------------------------------
             ИТОГО ВЕС = 10.0 ✅

    Формула:
        total_score = Σ(weight_i × score_i)
        final_score = round(total_score / 10.0, 2)

    Args:
        code: Python код для анализа.
        code_dir: директория с .coverage файлом.

    Returns:
        Dict:
            - final_score: итоговая оценка 0–10.
            - metrics: список всех 6 метрик.
            - total_metrics: 6.

    Логи:
        🎯 Финальная оценка: 8.47/10 (вес=10.0).
    """
    metrics = [
        analyze_pep8(code),
        analyze_complexity(code),
        analyze_docstrings(code),
        analyze_coverage(code_dir),
        analyze_duplicates(code),
        analyze_readability(code),
    ]

    total_score = sum(m["score"] * m["weight"] for m in metrics)
    total_weight = sum(m["weight"] for m in metrics)
    final_score = round(total_score / total_weight, 2) if total_weight else 0.0

    logger.success(f"🎯 Финальная оценка: {final_score}/10 (вес={total_weight})")
    return {
        "final_score": final_score,
        "metrics": metrics,
        "total_metrics": len(metrics),
    }
