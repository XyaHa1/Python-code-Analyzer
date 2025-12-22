"""Зависимости для API (CodeAssessor)."""

from backend.core.assessor import CodeAssessor
from typing import Generator


def get_assessor() -> Generator[CodeAssessor, None, None]:
    """Зависимость: CodeAssessor."""
    assessor = CodeAssessor()
    yield assessor
