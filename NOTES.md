# PassportPal â€” Development Notes

## D04 Â· Docker, Compose and tests

### The image

```text
Image details: NOT RECORDED
docker images passportpal:dev: PENDING
docker run --rm passportpal:dev id: PENDING
```

- Size: PENDING MB (target: under 400 MB)
- First build: PENDING s. After changing one line of code: PENDING s.
- Which step said CACHED, and why? PENDING â€” record the Docker build output.

### The stack

```text
docker compose ps -a: PENDING
docker compose logs migrate (first up): PENDING
docker compose logs migrate (after down + up): PENDING
```

### Breaking the database on purpose

```text
db stopped:  /health â†’ PENDING
db stopped:  /ready  â†’ PENDING
db started:  /ready  â†’ PENDING
```

Why should a load balancer stop sending traffic here but not restart the app?

The readiness endpoint tells the load balancer whether the application can currently serve requests. If the database is unavailable, traffic should stop reaching the application. The application itself should remain running so it can recover when the database becomes available again.

### Tests and coverage

```text
uv run poe test              â†’ PENDING: original D04 output
uv run poe test-integration  â†’ PENDING: original D04 output
coverage TOTAL, unit only    â†’ PENDING
coverage TOTAL, with integration tests â†’ PENDING
```

Two files or lines my coverage report says are never run, and whether they matter: PENDING â€” requires the coverage report.

---

## D05 Â· CI/CD and going live

### CI

- Workflow: `.github/workflows/ci.yml`
- CI checks: formatting, linting, type checking and tests.

### CD

- Workflow: `.github/workflows/cd.yml`
- Deployment configuration and health checks are included.

### Deployment

- Application health endpoint: `/health`
- Readiness endpoint: `/ready`
- Render live URL: PENDING â€” deployment not yet verified.

---

## D06 Â· Collecting the corpus

### Dataset

- Dataset documentation: `DATASET.md`
- Source list: `data/sources.csv`
- Manifest: `data/manifest.jsonl`
- Raw documents: `data/raw/`

### Fetching

- Script: `scripts/fetch.py`
- Parser script: `scripts/parse_corpus.py`
- Dataset report: `scripts/dataset_report.py`

### Validation

- Documents are collected from their source URLs.
- SHA-256 hashes are used to identify document content.
- The manifest records collected documents.

---

## D07 Â· Parser comparison

### Parser implementations

- PyMuPDF
- pypdf

### Comparison

- Script: `scripts/compare_parsers.py`
- Compare extracted text, page count and heading quality.

### Dataset parsing

- Script: `scripts/parse_corpus.py`
- Parsed documents are stored in the database.

---

## D08 Â· LLM gateway

### Implementation

- LLM gateway: `src/passportpal/llm/gateway.py`
- Chat endpoint: `src/passportpal/api/routes/chat.py`
- LLM call tracking: `src/passportpal/db/llm_calls.py`
- System prompt: `prompts/chat_system_v1.md`

### Features

- LLM provider abstraction.
- Fallback provider support.
- Streaming chat responses.
- LLM call tracking.
- Token usage and latency tracking.
- Error and fallback tracking.

### API

- Chat endpoint: `/v1/chat`
- Health endpoint: `/health`
- Readiness endpoint: `/ready`

### Tests

- Gateway unit tests: `tests/unit/test_gateway.py`
- Chat API tests: `tests/unit/test_chat_api.py`
- LLM tracking tests: `tests/integration/test_llm_calls.py`

### LLM ping

```powershell
uv run python scripts/llm_ping.py
```

### Provider configuration and performance

- Primary: gemini-3.8-flash (Gemini) â€” as recorded in the original D08 notes.
- Fallback: openai/gpt-oss-20b (Groq).
- First question on my laptop: first words after PENDING s, total PENDING s, tokens in PENDING / out PENDING, cost Rs PENDING.
- Same question on my live URL (second, awake request): first words after PENDING s. Day 1 target: under 1.5 s.

### Tokens: English against Tamil

| Message | tokens in |
|---|---:|
| "Hi" (baseline: mostly my system prompt) | PENDING |
| The English sentence | PENDING |
| The same sentence in Tamil | PENDING |

- The Tamil message needs about PENDING times the tokens of the English one.

### What the model does without my documents

- Question 6 ("When will my police verification be done?"): exact response PENDING.
- A detail it got wrong or invented (question â†’ what it said â†’ what is true): PENDING.
- The off-topic question: did it decline in one sentence? PENDING.

### Fallback and circuit breaker

- With the primary broken: provider Gemini, fallback Groq; first words after PENDING s.
- The question at which "llm call gemini ... error" stopped appearing in the log: number PENDING.

### The bill

- `/v1/usage` today: calls PENDING, errors PENDING, fallbacks PENDING, cost Rs PENDING.
- Average per answered question: Rs PENDING (my Day 1 target: under Rs 0.50).

### One thing that went wrong today, and how I fixed it

PENDING â€” record the actual D08 issue and fix.

---

## D09 Â· Prompt engineering and structured extraction

### Prompt evaluation

Test dataset: `eval/prompt_testset.jsonl`

- Number of test cases: 20
- Evaluation command: `uv run python scripts/compare_prompts.py`

| Prompt version | Correct | Accuracy |
|---|---:|---:|
| classify_v1.md | 20/20 | 100% |
| classify_v2.md | 20/20 | 100% |
| classify_v3.md | 20/20 | 100% |

### Structured passport extraction

- Prompt: `prompts/extract_v1.md`
- Implementation: `src/passportpal/llm/extract.py`
- Function: `extract_fields()`
- Output fields:
  - `case_type`
  - `document`
  - `annexure`
  - `fee`
  - `condition`

- Missing or unknown values are returned as `None`.
- Empty input and invalid JSON are rejected.
- LLM calls use the gateway with purpose `passport_extraction` and prompt version `extract_v1`.

### Extraction unit tests

Command:

```powershell
uv run pytest -q tests/unit/test_extract.py
```

Result: 5 passed.

### Overall non-integration tests

Original recorded result:

```powershell
uv run pytest -q --ignore=tests/integration
```

Result: 41 passed.

Latest verified complete test suite:

```powershell
uv run pytest -q
```

Result: **94 passed**.

### Integration tests

Command:

```powershell
# Configure TEST_DATABASE_URL locally; do not store credentials in NOTES.md.
uv run pytest tests/integration -q --tb=short
```

Result: **8 passed**.

The PostgreSQL test database was configured and all integration tests passed.

---

## D10 Â· Queue and worker

### Queue and ingestion report

- Report script: `scripts/ingest_report.py`
- Report output: `docs/INGEST_REPORT.md`
- Database used for the corrected report: local Docker PostgreSQL database `app`, port `5433`.
- First report-generation attempt used the wrong database and showed zero documents and pages.
- The database connection was corrected using:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://app:app@localhost:5433/app"
uv run python scripts/ingest_report.py
```

- Documents in the database: **6**.
- Pages: **94**.
- Estimated text tokens: **32,196** (characters divided by 4).
- Ingest jobs started: **5**.
- Ingest items: **10**.
- Items finished (done or skipped): **4**.
- Items needing more than one try: **5**.
- Dead-letter items: **6**.
- Total records in the `llm_calls` table: **19**.

### First run and pace

- First run: PENDING documents queued, finished in PENDING s.
- Done: PENDING, skipped: PENDING, failed: PENDING.
- Pace: PENDING s per document.
- `INGEST_RPM = 12`.
- `INGEST_CONCURRENCY = 1`.

### Kill test

- Queued: 20. At the kill: queued PENDING, running PENDING, done PENDING, failed PENDING.
- After the new worker: done PENDING + skipped PENDING + failed PENDING = PENDING (must be 20).
- Documents in the database: PENDING, different IDs: PENDING (must be equal).
- The interrupted items came back after PENDING seconds. Why that long: PENDING.
- Why nothing was doubled (one sentence, in my own words): PENDING â€” the 20-item recovery test still needs verification.

### Dead-letter list

| Stage (parse / extract / download / gave up) | Items | What I did |
|---|---:|---|
| Extract | 3 | Recorded extraction failures for investigation |
| Gave up | 2 | Recorded items that reached the retry limit |
| Parse | 1 | Recorded the parsing failure |
| **Total** | **6** | **Dead-letter items reported by the ingestion report** |

### Live ingestion

- PassportPal on Render: PENDING of 5 documents done, PENDING failed. The reasons: PENDING.
- A request without the token gets status PENDING â€” verify on the deployed application.
- Render deployment and live URL: PENDING.

### Week 2 against Monday's estimate

- `docs/CAPACITY.md` said: PENDING pages, PENDING tokens.
- `docs/INGEST_REPORT.md` says: **94 pages, 32,196 estimated tokens**.
- The difference, and why: PENDING â€” compare the capacity estimate with the corrected report.

### Report issues still to fix

- The report currently displays `ÃƒÂ·` instead of `Ã·` and `Ã‚Â·` instead of `Â·`.
- The report currently shows 0 extraction model calls, although the database contains 19 total `llm_calls` records.
- These are not yet reconciled. The 19 records should not automatically be treated as 19 extraction calls.

### Git and CI

- Day 10 commit: `c7e054d` â€” Complete PassportPal Day 10 ingestion.
- Branch: `feat/day-10-queue`.
- Pull request: **#19**.
- Pull request successfully merged into `main`.
- Merge commit: `bbfb282`.
- GitHub Actions workflow: green check mark / passed.
- `app.db` was removed from Git tracking while the local copy was preserved.
- Local verification: `Test-Path app.db` returned `True`.
- Full test suite: **94 passed**.
- Ruff checks: passed.
- Pre-commit checks: passed.
- Push to GitHub: successful.

### One thing that went wrong today, and how I fixed it

The ingestion report initially displayed zero documents and pages because it was connected to the wrong database. I checked the database configuration, identified the local Docker PostgreSQL database on port 5433, changed the `DATABASE_URL` environment variable, and regenerated the report. The corrected report showed 6 documents and 94 pages.

---

## Final project status

- D04: Historical Docker and coverage measurements need to be filled in.
- D05: CI/CD configuration recorded; live deployment needs verification.
- D06: Corpus collection documentation recorded.
- D07: Parser comparison documentation recorded.
- D08: LLM gateway implementation and feature notes recorded; performance measurements remain to be filled in.
- D09: Prompt evaluation and extraction tests recorded; integration tests subsequently verified with PostgreSQL.
- D10: Implementation merged into `main`; report discrepancies, 20-item kill/restart verification, remaining notes and Render deployment still need completion.

**Latest verified test result:** 94 passed.

**Day 10 merge status:** Successfully merged into `main`.
