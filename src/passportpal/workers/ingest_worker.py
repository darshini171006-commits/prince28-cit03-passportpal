"""Resumable PassportPal ingestion worker."""

import argparse
import asyncio
import json
import logging
from pathlib import Path
from uuid import uuid4

from sqlalchemy.ext.asyncio import async_sessionmaker

from passportpal.config import get_settings
from passportpal.db.session import make_engine, make_sessionmaker
from passportpal.ingest.fetch import Manifest, fetch_all, read_sources
from passportpal.ingest.parse import ParseError, parse_file
from passportpal.ingest.store import (
    document_id,
    parsed_ids,
    save_document,
    save_failure,
)

logger = logging.getLogger(__name__)


def write_status(root: Path, job_id: str, status: dict) -> None:
    """Atomically save job status."""
    directory = root / "data" / "ingest_jobs"
    directory.mkdir(parents=True, exist_ok=True)

    destination = directory / f"{job_id}.json"
    temporary = destination.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(status, indent=2),
        encoding="utf-8",
    )
    temporary.replace(destination)


def read_status(root: Path, job_id: str) -> dict | None:
    """Read a previously saved ingestion job status."""
    path = root / "data" / "ingest_jobs" / f"{job_id}.json"

    if not path.is_file():
        return None

    return json.loads(path.read_text(encoding="utf-8"))


async def run_ingestion_job(
    job_id: str,
    sessionmaker: async_sessionmaker,
    *,
    root: Path = Path("."),
    max_files: int | None = None,
) -> dict:
    """Fetch and parse sources. Re-running skips completed work."""

    if max_files is not None and max_files < 1:
        raise ValueError("max_files must be at least 1")

    status = {
        "job_id": job_id,
        "status": "running",
        "fetch": {},
        "parsed": 0,
        "skipped": 0,
        "failed": 0,
        "message": "Ingestion started",
    }

    write_status(root, job_id, status)

    try:
        sources_path = root / "data" / "sources.csv"
        sources = read_sources(sources_path)

        status["source_count"] = len(sources)
        write_status(root, job_id, status)

        fetch_counts = await fetch_all(sources, root=root)

        status["fetch"] = fetch_counts
        status["message"] = "Downloads checked; parsing downloaded files"
        write_status(root, job_id, status)

        manifest = Manifest(root / "data" / "manifest.jsonl")

        async with sessionmaker() as session:
            existing_ids = await parsed_ids(session)
            processed = 0

            for record in manifest.records.values():
                if record.get("status") != "downloaded":
                    continue

                file_path = root / record["path"]

                if not file_path.is_file():
                    status["failed"] += 1
                    continue

                external_id = document_id(record["sha256"])

                if external_id in existing_ids:
                    status["skipped"] += 1
                    continue

                try:
                    parsed = await asyncio.to_thread(parse_file, file_path)

                    await save_document(session, record, parsed)

                    existing_ids.add(external_id)
                    status["parsed"] += 1

                except ParseError as exc:
                    await save_failure(session, record, exc)
                    status["failed"] += 1

                except Exception as exc:
                    logger.exception(
                        "Unexpected ingestion error for %s",
                        file_path,
                    )

                    error = ParseError("unexpected_error", str(exc))
                    await save_failure(session, record, error)
                    status["failed"] += 1

                processed += 1
                status["message"] = f"Processed {processed} file(s)"

                # Pause immediately after processing the requested number.
                if max_files is not None and processed >= max_files:
                    status["status"] = "paused"
                    status["message"] = "Paused at the requested file limit; run again to resume"
                    write_status(root, job_id, status)
                    return status

                write_status(root, job_id, status)

        status["status"] = "completed"
        status["message"] = "Ingestion finished"

    except Exception as exc:
        logger.exception("Ingestion job %s failed", job_id)

        status["status"] = "failed"
        status["message"] = str(exc)[:500]

    write_status(root, job_id, status)
    return status


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run PassportPal ingestion")

    parser.add_argument("--job-id", default=None)
    parser.add_argument(
        "--max-files",
        type=int,
        default=None,
        help="Process at most this many new files, useful for restart testing",
    )

    args = parser.parse_args()

    settings = get_settings()
    engine = make_engine(settings)
    sessionmaker = make_sessionmaker(engine)

    job_id = args.job_id or str(uuid4())

    try:
        result = await run_ingestion_job(
            job_id,
            sessionmaker,
            root=Path.cwd(),
            max_files=args.max_files,
        )

        print(json.dumps(result, indent=2))

    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
