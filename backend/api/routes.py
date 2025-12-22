"""Все API роуты в 1 файле для Code Quality Assessment Tool."""

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from typing import Dict, Any
from loguru import logger
import os
import shutil

from backend.core.assessor import CodeAssessor
from backend.api.deps import get_assessor
from backend.utils.storage import save_report, load_report
from backend.utils.zip_handler import prepare_project_for_analysis


router = APIRouter(prefix="/api", tags=["assessment"])


@router.post("/assess")
async def assess_code(
    code: str = Form(None, description="Python код напрямую"),
    zip_file: UploadFile = File(None, description="Архив с кодом"),
    assessor: CodeAssessor = Depends(get_assessor),
) -> Dict[str, Any]:
    """
    Главный эндпоинт: анализ кода (code ИЛИ zip_file).

    Args:
        code: Python код напрямую
        zip_file: ZIP архив с .py файлами
        assessor: CodeAssessor (Depends)

    Returns:
        {"success": True, "data": результат, "report_id": str}

    Raises:
        400: нет code/zip_file или пустой код
        500: внутренняя ошибка
    """

    if zip_file and zip_file.size > 25 * 1024 * 1024:
        raise HTTPException(413, "ZIP архив слишком большой (макс. 25MB)")

    temp_dir = None
    tests_exit_code = None

    try:
        code_to_analyze = ""

        if zip_file:
            # Новый путь: полноценная подготовка проекта
            (temp_dir,
             code_to_analyze,
             tests_exit_code) = prepare_project_for_analysis(zip_file)
            if not code_to_analyze:
                raise HTTPException(400, "Код не найден в ZIP или пустой")
            logger.info(f"📦 ZIP: анализируем проект в {temp_dir}")
        elif code:
            code_to_analyze = code
        else:
            raise HTTPException(400, "Требуется 'code' ИЛИ 'zip_file'")

        if not code_to_analyze:
            raise HTTPException(400, "Код не найден или пустой")

        # Анализ (coverage учитывается через analyze_coverage(temp_dir))
        result = (assessor.assess
                  (code_to_analyze, temp_dir if temp_dir else "."))
        # При желании можно добавить статус тестов в результат:
        # result["tests_exit_code"] = tests_exit_code

        report_id = save_report(result)

        logger.success(f"/assess: "
                       f"{result['final_score']}/10, "
                       f"report_id={report_id}")
        return {
            "success": True,
            "data": result,
            "report_id": report_id,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"🔴 /assess: {e}")
        raise HTTPException(500, str(e))
    finally:
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
                logger.info(f"🧹 {temp_dir} удалена")
            except Exception as e:
                logger.warning(f"⚠️ Очистка {temp_dir}: {e}")


@router.get("/reports/{report_id}")
async def get_report(report_id: str) -> Dict[str, Any]:
    """
    Получить отчет по ID.

    Args:
        report_id: UUID отчета (8 символов)

    Returns:
        {"success": True, "data": отчет}

    Raises:
        404: отчет не найден
        500: ошибка загрузки
    """
    try:
        report_data = load_report(report_id)
        logger.info(f"📥 /reports/{report_id}: загружен")
        return {"success": True, "data": report_data}
    except Exception as e:
        logger.warning(f"🟡 /reports/{report_id}: {e}")
        raise HTTPException(404, f"Отчет {report_id} не найден")
