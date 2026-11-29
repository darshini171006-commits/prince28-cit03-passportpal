"""Pydantic schema for extracted passport document metadata."""

from pydantic import BaseModel


class DocMeta(BaseModel):
    """Structured fields extracted from a passport-related document."""

    case_type: str | None = None
    document: str | None = None
    annexure: str | None = None
    fee: str | None = None
    condition: str | None = None
