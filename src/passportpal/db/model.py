"""Database models for PassportPal."""

from datetime import date, datetime
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import text as sql_text

# from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, REAL
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# SQLite-compatible JSON for tests and PostgreSQL JSONB in production.
json_type = JSON().with_variant(JSONB(), "postgresql")


class Base(DeclarativeBase):
    """Base class for all database models."""

    metadata = MetaData(naming_convention=NAMING)


class Document(Base):
    """Stores uploaded and processed documents."""

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    external_id: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
    )

    title: Mapped[str] = mapped_column(Text, nullable=False)

    source_url: Mapped[str | None] = mapped_column(Text)

    licence: Mapped[str | None] = mapped_column(String(200))

    doc_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        server_default="record",
    )

    published_on: Mapped[date | None] = mapped_column(Date)

    sha256: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
    )

    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        json_type,
        nullable=False,
        server_default=sql_text("'{}'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    pages: Mapped[list["Page"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __table_args__ = (
        Index("ix_documents_doc_type", "doc_type"),
        Index(
            "ix_documents_metadata_gin",
            "metadata",
            postgresql_using="gin",
            postgresql_ops={"metadata": "jsonb_path_ops"},
        ).ddl_if(dialect="postgresql"),
    )


class Page(Base):
    """Stores extracted text and headings for each document page."""

    __tablename__ = "pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    page_no: Mapped[int] = mapped_column(Integer, nullable=False)

    text: Mapped[str] = mapped_column(Text, nullable=False)

    headings: Mapped[list[Any]] = mapped_column(
        json_type,
        nullable=False,
        server_default=sql_text("'[]'"),
    )

    document: Mapped["Document"] = relationship(back_populates="pages")

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "page_no",
            name="uq_pages_document_page",
        ),
        CheckConstraint(
            "page_no >= 1",
            name="page_no_positive",
        ),
    )


class ParseFailure(Base):
    """Tracks documents that failed during parsing."""

    __tablename__ = "parse_failures"

    path: Mapped[str] = mapped_column(Text, primary_key=True)

    sha256: Mapped[str] = mapped_column(String(64), nullable=False)

    source_url: Mapped[str | None] = mapped_column(Text)

    reason: Mapped[str] = mapped_column(String(100), nullable=False)

    detail: Mapped[str] = mapped_column(Text, nullable=False)

    attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sql_text("1"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class LlmCall(Base):
    """Tracks language model calls, usage, latency and cost."""

    __tablename__ = "llm_calls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    request_id: Mapped[str] = mapped_column(String(64), index=True)

    provider: Mapped[str] = mapped_column(String(40))

    model: Mapped[str] = mapped_column(String(80))

    purpose: Mapped[str] = mapped_column(
        String(40),
        server_default="chat",
    )

    prompt_version: Mapped[str] = mapped_column(
        String(80),
        server_default="",
    )

    status: Mapped[str] = mapped_column(String(10))

    error: Mapped[str] = mapped_column(Text, server_default="")

    tokens_in: Mapped[int] = mapped_column(server_default="0")

    tokens_out: Mapped[int] = mapped_column(server_default="0")

    latency_ms: Mapped[int] = mapped_column(server_default="0")

    cost_inr: Mapped[float] = mapped_column(
        Numeric(12, 6),
        server_default="0",
    )

    fallback_used: Mapped[bool] = mapped_column(
        server_default=sql_text("false"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
    )


class IngestJob(Base):
    """One request to ingest a batch of documents. Its items carry the real state."""

    __tablename__ = "ingest_jobs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    requested: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["IngestItem"]] = relationship(
        back_populates="job", cascade="all, delete-orphan"
    )


class IngestItem(Base):
    """One document in a batch: queued -> running -> done / skipped / failed."""

    __tablename__ = "ingest_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[str] = mapped_column(
        ForeignKey("ingest_jobs.id", ondelete="CASCADE"), index=True
    )
    record: Mapped[dict[str, Any]] = mapped_column(JSONB)  # the manifest line: url, path, sha256
    status: Mapped[str] = mapped_column(String(10), server_default="queued", index=True)
    attempts: Mapped[int] = mapped_column(server_default="0")
    error: Mapped[str] = mapped_column(Text, server_default="")
    pages: Mapped[int] = mapped_column(server_default="0")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    job: Mapped[IngestJob] = relationship(back_populates="items")


class Chunk(Base):
    """A piece of a document: the unit that is embedded, searched and cited."""

    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), index=True
    )
    # small-to-big: a chunk may point at a bigger chunk of the same section (kind "parent")
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("chunks.id", ondelete="CASCADE"), index=True
    )
    strategy: Mapped[str] = mapped_column(String(20))  # fixed or structure
    ordinal: Mapped[int]  # position inside the document, in reading order
    kind: Mapped[str] = mapped_column(String(10), server_default="text")
    page_no: Mapped[int]  # the page a citation points to
    page_end: Mapped[int]
    headings: Mapped[list[str]] = mapped_column(JSONB, server_default="[]")
    # Copied from the document, so that a filtered search never needs a join.
    metadata_: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, server_default="{}")
    tokens: Mapped[int]
    sha256: Mapped[str] = mapped_column(String(64), index=True)  # of the text: the cache key
    text: Mapped[str] = mapped_column(Text)
    # The chunk as a point in space. 768 must equal EMBED_DIMS. Empty until the chunk is indexed.
    embedding: Mapped[list[float] | None] = mapped_column(Vector(768))

    __table_args__ = (
        UniqueConstraint("document_id", "strategy", "ordinal", name="uq_chunks_position"),
        # HNSW: a graph that finds near neighbours without comparing with every row
        Index(
            "ix_chunks_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_with={"m": 16, "ef_construction": 64},
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
        Index(
            "ix_chunks_metadata_gin",
            "metadata",
            postgresql_using="gin",
            postgresql_ops={"metadata": "jsonb_path_ops"},
        ),
    )



class EmbeddingCache(Base):
    """A vector we already computed: one row per (text, model, size). Never paid for twice."""

    __tablename__ = "embedding_cache"

    sha256: Mapped[str] = mapped_column(String(64), primary_key=True)  # of the chunk text
    model: Mapped[str] = mapped_column(String(80), primary_key=True)
    dims: Mapped[int] = mapped_column(primary_key=True)
    vector: Mapped[list[float]] = mapped_column(ARRAY(REAL))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
