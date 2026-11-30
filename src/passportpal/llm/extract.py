"""Extract structured passport information using the LLM gateway."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from passportpal.db.model import Document, Page
from passportpal.llm.gateway import LLMError, LLMGateway, LLMUnavailable

PROMPT_PATH = Path("prompts/extract_v1.md")
FIELDS = ("case_type", "document", "annexure", "fee", "condition")


@dataclass
class ExtractionResult:
    """Validated extraction output and any problems encountered."""

    record: dict[str, Any] | None = None
    errors: list[str] = field(default_factory=list)


def _parse_json(response: str) -> dict[str, Any]:
    """Extract one JSON object from a provider response."""
    text = response.strip()

    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
        if text.endswith("```"):
            text = text[:-3].strip()

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("The LLM response does not contain a JSON object.")

    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError as exc:
        raise ValueError("The LLM returned invalid JSON.") from exc

    if not isinstance(data, dict):
        raise ValueError("The LLM response must be a JSON object.")

    return data


async def extract_fields(
    text: str,
    gateway: LLMGateway,
    *,
    prompt_path: Path = PROMPT_PATH,
) -> dict[str, Any]:
    """Extract the five PassportPal fields using the configured prompt."""
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    system_prompt = prompt_path.read_text(encoding="utf-8")

    result = await gateway.generate(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text.strip()},
        ],
        purpose="passport_extraction",
        prompt_version="extract_v1",
        temperature=0,
    )

    extracted = _parse_json(result.text)

    return {
        name: (
            extracted.get(name) if extracted.get(name) not in ("", "unknown", "Unknown") else None
        )
        for name in FIELDS
    }


# Alternative descriptive name retained for existing callers.
extract_passport_info = extract_fields


async def document_text(
    session: AsyncSession,
    document: Document,
    max_chars: int,
) -> str:
    """Read a document's pages in order and return bounded text for extraction."""
    result = await session.scalars(
        select(Page).where(Page.document_id == document.id).order_by(Page.page_no)
    )
    pages = result.all()

    text = "\n\n".join(page.text or "" for page in pages)
    return text[:max_chars] if max_chars > 0 else text


async def extract(
    gateway: Any,
    schema: type,
    prompt: str,
    version: str,
    title: str,
    text: str,
) -> ExtractionResult:
    """Run schema-based extraction for the background ingestion worker."""
    if not text or not text.strip():
        return ExtractionResult(errors=["empty extraction input"])

    try:
        reply = await gateway.generate(
            [
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": f"Document title: {title}\n\nDocument text:\n{text.strip()}",
                },
            ],
            purpose="document_extraction",
            prompt_version=version,
            temperature=0,
            max_tokens=4096,
        )

    except (LLMError, LLMUnavailable):
        # Provider failures must reach the worker's retry mechanism.
        raise

    except Exception as exc:
        return ExtractionResult(errors=[f"provider extraction failed: {exc}"])

    response = (reply.text or "").strip()

    if not response:
        return ExtractionResult(errors=["empty extraction response"])

    if reply.finish_reason == "length":
        return ExtractionResult(errors=["extraction response was truncated"])

    try:
        data = _parse_json(response)
        validated = schema.model_validate(data)
    except Exception as exc:
        return ExtractionResult(errors=[f"invalid extraction response: {exc}"])

    return ExtractionResult(record=validated.model_dump(), errors=[])


async def save(
    session: AsyncSession,
    document: Document,
    result: ExtractionResult,
    version: str,
) -> None:
    """Save extraction output and prompt version in document metadata."""
    metadata = dict(document.metadata_ or {})

    if result.record is None:
        metadata["extract"] = {
            "prompt": version,
            "error": result.errors[-1] if result.errors else "extraction failed",
        }
    else:
        # Keep extracted fields directly searchable in document metadata.
        metadata.update(result.record)

        metadata["extract"] = {
            "prompt": version,
            "record": result.record,
        }

    # Reassign the JSON field so SQLAlchemy detects the change.
    document.metadata_ = metadata
    await session.flush()
