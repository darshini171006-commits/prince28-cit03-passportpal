"""Root-level entry point for the PassportPal ingestion worker."""

from passportpal.workers.ingest_worker import main

if __name__ == "__main__":
    import asyncio
    import logging

    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
