from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def now(): return datetime.utcnow()

class Scheme(Base):
    __tablename__ = "schemes"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    level: Mapped[str] = mapped_column(String(10))            # central | state
    state_code: Mapped[str | None] = mapped_column(String(2))  # e.g. PB; null = all India
    status: Mapped[str] = mapped_column(String(10), default="draft")  # draft | verified | expired
    official_url: Mapped[str] = mapped_column(String(500))
    deadline: Mapped[date | None] = mapped_column(Date)
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime)
    verified_by: Mapped[str | None] = mapped_column(String(100))
    translations: Mapped[list["SchemeTranslation"]] = relationship(cascade="all, delete-orphan")
    rules: Mapped[list["SchemeRule"]] = relationship(cascade="all, delete-orphan")
    documents: Mapped[list["SchemeDocument"]] = relationship(cascade="all, delete-orphan")
    sources: Mapped[list["SchemeSource"]] = relationship(cascade="all, delete-orphan")

class SchemeTranslation(Base):
    __tablename__ = "scheme_translations"
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id"))
    lang: Mapped[str] = mapped_column(String(2))  # en | hi | pa
    name: Mapped[str] = mapped_column(String(300))
    summary: Mapped[str] = mapped_column(Text)
    how_to_apply: Mapped[str | None] = mapped_column(Text)

class SchemeRule(Base):
    __tablename__ = "scheme_rules"
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id"))
    field: Mapped[str] = mapped_column(String(50))
    op: Mapped[str] = mapped_column(String(10))
    value: Mapped[object] = mapped_column(JSON)
    label: Mapped[dict] = mapped_column(JSON)

class SchemeDocument(Base):
    __tablename__ = "scheme_documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id"))
    doc_key: Mapped[str] = mapped_column(String(50))
    label: Mapped[dict] = mapped_column(JSON)

class SchemeSource(Base):
    """Official page a scheme's facts come from; content_hash powers change detection."""
    __tablename__ = "scheme_sources"
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id"))
    url: Mapped[str] = mapped_column(String(500))
    title: Mapped[str | None] = mapped_column(String(300))
    content_hash: Mapped[str | None] = mapped_column(String(64))
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime)

class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[datetime] = mapped_column(DateTime, default=now)
    actor: Mapped[str] = mapped_column(String(100))
    action: Mapped[str] = mapped_column(String(50))
    scheme_slug: Mapped[str | None] = mapped_column(String(100))
    detail: Mapped[dict | None] = mapped_column(JSON)
