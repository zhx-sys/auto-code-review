import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.config import DATABASE_URL, STORAGE_DIR
from app.models import Base

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db():
    async with async_session() as session:
        yield session


def db_factory():
    """返回一个新的 AsyncSession，用于后台任务。"""
    return async_session()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    os.makedirs(os.path.join(STORAGE_DIR, "sources"), exist_ok=True)
    os.makedirs(os.path.join(STORAGE_DIR, "reports"), exist_ok=True)
    yield
    await engine.dispose()


app = FastAPI(title="Auto Code Review", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api import review, reports  # noqa: E402

app.include_router(review.router, prefix="/api", tags=["review"])
app.include_router(reports.router, prefix="/api", tags=["reports"])


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
