import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, Float, JSON, DateTime, ForeignKey, Text
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


def _utcnow():
    return datetime.now(timezone.utc)


def _new_id():
    return uuid.uuid4().hex[:12]


class Task(Base):
    __tablename__ = "task"

    id = Column(String(12), primary_key=True, default=_new_id)
    status = Column(String(16), default="pending")  # pending / scanning / completed / failed
    language = Column(String(16), nullable=True)
    source_code_path = Column(String(512), nullable=True)
    score = Column(Integer, nullable=True)
    dimensions = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    report = relationship("Report", back_populates="task", uselist=False, cascade="all, delete-orphan")


class Report(Base):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(12), ForeignKey("task.id"), unique=True)
    format = Column(String(8), default="markdown")  # markdown / json
    file_path = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    task = relationship("Task", back_populates="report")
