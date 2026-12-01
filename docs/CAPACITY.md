# Capacity plan

The following measurements are based on the actual downloaded corpus. Estimates for the 800-page target are projections, not actual database usage or provider billing. Verify storage and embedding usage against the deployed services.

<!-- generated:start -->
## Measured on my start corpus (2026-11-28 04:46 UTC)

| What | Value |
|---|---|
| Files | 6 |
| Size on disk | 6.6 MB |
| Pages (PDF pages + 1 per 3,000 characters of text/HTML) | 120 |
| Characters of text | 148,260 |
| Estimated tokens (characters / 4) | 37,065 |
| Tokens per page | 309 |
| PDFs with almost no text (scanned? OCR is Day 7) | 2 |
| Files not measured (zip, xlsx, unreadable) | 0 |

## Estimate for the full corpus (target: 800 pages)

| What | How | Value |
|---|---|---|
| Scale factor | target / measured | x 6.7 |
| Tokens | measured tokens x scale | 0.25 M |
| Raw files | measured MB x scale | 44 MB |
| Chunks | tokens / 400 x 1.15 overlap | 710 |
| Embedding cost, one time | tokens x 1.15 x $0.15 per 1M | $0.04 = Rs 4 |
| Vector storage | chunks x 768 numbers x 4 bytes | 2 MB |
| Text in Postgres | characters x scale x 1.2 | 1 MB |

Assumptions: 4 characters per token, 400-token chunks, 768-dimension embeddings at $0.15 per 1M tokens, Rs 95 per US dollar.
<!-- generated:end -->

## Vectors (Day 12)

<!-- vectors:start -->
Measured today: 1 chunks from 2 pages = 0.5 chunks per page, 17 tokens.

| | Today | Full target (800 pages) |
|---|---|---|
| Chunks | 1 | 400 |
| Vectors at 768 numbers | 0.0 MB | 1.2 MB |
| The same at 3072 numbers | 0.0 MB | 4.9 MB |
| The same at 256 numbers | 0.0 MB | 0.4 MB |
| Embedding everything once, list price | Rs 0.00 | Rs 0.10 |

Rule: memory = chunks x numbers per vector x 4 bytes. Allow the same again for the index.
For 1,000,000 chunks at 768 numbers: 3.1 GB of vectors.
<!-- vectors:end -->
