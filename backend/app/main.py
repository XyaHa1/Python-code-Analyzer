"""FastAPI приложение Code Quality Assessment Tool v1.0.0.

Продакшен FastAPI сервер:
- API: /api/assess (POST code/zip), /api/reports/{id} (GET)
- UI: / (SPA frontend/static/index.html)
- Статические файлы: /static/ (CSS/JS)
- Мониторинг: /health, /stats, /docs

Запуск: uvicorn backend.app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from .config import settings
from .logger import init_logger
from backend.api.routes import router

# 🔧 ИНИЦИАЛИЗАЦИЯ ЛОГГЕРА (ПЕРВЫМ!)
init_logger()

# 🚀 FASTAPI ПРИЛОЖЕНИЕ
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Автоматическая оценка качества Python кода по 6 метрикам:\n"
        "PEP8(3.0) + Complexity(2.0) + Docstrings(1.5) + Coverage(2.0) + "
        "Duplicates(1.0) + Readability(1.5) = 10.0"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# 🌐 CORS (frontend + Swagger UI)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 📁 СТАТИЧЕСКИЕ ФАЙЛЫ (ПЕРВЫМ!)
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

# ✅ API РОУТЫ
app.include_router(router)


# 🏠 ГЛАВНАЯ СТРАНИЦА (SPA)
@app.get("/", response_class=HTMLResponse)
async def index():
    """
    Главная страница - Single Page Application (SPA).

    Returns:
        HTMLResponse: frontend/static/index.html или 503 если отсутствует
    """
    try:
        with open("frontend/static/index.html", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(
            content="""
            <h1>🚧 Frontend не настроен</h1>
            <p>Создайте <code>frontend/static/index.html</code></p>
            <p>API доступно: <a href="/docs">/docs</a>
            | <a href="/health">/health</a></p>
            """,
            status_code=503,
        )


# ❤️ HEALTH CHECK (Kubernetes/Docker)
@app.get("/health", tags=["health"])
async def health():
    """Проверка работоспособности сервиса."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "metrics_count": 6,
        "endpoints": ["/api/assess", "/api/reports/{id}"],
        "timestamp": "ok",
    }


# 📈 СТАТИСТИКА (artifacts/)
@app.get("/stats", tags=["monitoring"])
async def stats():
    """
    Статистика использования сервиса.

    Returns:
        Dict: отчеты, логи, метрики
    """
    try:
        from backend.utils.storage import REPORTS_DIR
        from pathlib import Path

        reports = len(list(REPORTS_DIR.glob("*.json")))
        logs_path = Path("artifacts/logs")
        logs = len(list(logs_path.glob("*.log"))) if logs_path.exists() else 0

        return {
            "reports_saved": reports,
            "logs_files": logs,
            "metrics_count": 6,
            "total_weight": 10.0,
            "status": "active",
        }
    except Exception:
        return {
            "reports_saved": 0,
            "logs_files": 0,
            "metrics_count": 6,
            "total_weight": 10.0,
            "status": "ready",
        }
