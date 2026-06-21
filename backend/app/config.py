import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE_DIR = os.path.join(os.path.dirname(BASE_DIR), "storage")

DATABASE_URL = f"sqlite+aiosqlite:///{BASE_DIR}/data.db"

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

MAX_FILE_SIZE = 1 * 1024 * 1024       # 1MB
MAX_FILE_LINES = 5000

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".txt": "text",
}
