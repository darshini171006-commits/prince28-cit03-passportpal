# PassportPal — Development Notes

## D04 · Docker, Compose and tests

### The image

```text
Image details: NOT RECORDED
docker images passportpal:dev: PENDING
docker run --rm passportpal:dev id: PENDING
```

- Size: PENDING MB (target: under 400 MB).
- First build: PENDING s. After changing one line of code: PENDING s.
- Which step said CACHED, and why? PENDING — record the Docker build output.

### The stack

```text
docker compose ps -a: PENDING
docker compose logs migrate (first up): PENDING
docker compose logs migrate (after down + up): PENDING
```

### Breaking the database on purpose

```text
db stopped:  /health → PENDING
db stopped:  /ready  → PENDING
db started:  /ready  → PENDING
```

**Why should a load balancer stop sending traffic here but not restart the app?**

The readiness endpoint tells the load balancer whether the application can currently serve requests. If the database is unavailable, traffic should stop reaching the application. The application itself should remain running so it can recover when the database becomes available again.

### Tests and coverage

```text
uv run poe test              → PENDING: original D04 output
uv run poe test-integration  → PENDING: original D04 output
coverage TOTAL, unit only    → PENDING
coverage TOTAL, with integration tests → PENDING
```

Two files or lines my coverage report says are never run, and whether they matter: PENDING — requires the coverage report.

---

## D05 · CI/CD and going live

### CI

- Workflow: `.github/workflows/ci.yml`
- CI checks: formatting, linting, type checking and tests.

### CD

- Workflow: `.github/workflows/cd.yml`
- Deployment configuration and health checks are included.

### Deployment

- Hosting platform: Render.
- Service name: `passportpal`.
- Live URL: https://passportpal.onrender.com
- Health endpoint: `/health`
- Readiness endpoint: `/ready`

**Verified deployment details — November 30, 2026**

- Render deployment status: **Deploy succeeded — Live**.
- Deployment source: merge commit `bbfb282`.
- Production environment: `production`.
- Application name returned by health endpoint: `passportpal`.
- `/health`: **HTTP 200 — passed**.
- Health response status: `ok`.
- `/ready`: **not ready — database check failed**.
- Readiness response: `{"status":"not_ready","checks":{"database":false}}`.
- Root path `/`: returns HTTP 404 because no root route is configured.

**Deployment conclusion:** The application is deployed and its health endpoint responds successfully. Production database readiness is not yet verified because the `/ready` check reports `database: false`.

---

## D06 · Collecting the corpus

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

## D07 · Parser comparison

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

## D08 · LLM gateway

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

- Primary: gemini-3.8-flash (Gemini), as recorded in the original D08 notes.
- Fallback: openai/gpt-oss-20b (Groq).
- First question on my laptop: first words after PENDING s, total PENDING s, tokens in PENDING / out PENDING, cost Rs PENDING.
- Same question on my live URL (second, awake request): first words after PENDING s. Day 1 target: under 1.5 s.

### Tokens: English against Tamil

| Message | Tokens in |
|---|---:|
| "Hi" (baseline: mostly my system prompt) | PENDING |
| The English sentence | PENDING |
| The same sentence in Tamil | PENDING |

- The Tamil message needs about PENDING times the tokens of the English one.

### What the model does without my documents

- Question 6 ("When will my police verification be done?"): exact response PENDING.
- A detail it got wrong or invented (question → what it said → what is true): PENDING.
- The off-topic question: did it decline in one sentence? PENDING.

### Fallback and circuit breaker

- With the primary broken: provider Gemini, fallback Groq; first words after PENDING s.
- The question at which "llm call gemini ... error" stopped appearing in the log: number PENDING.

### The bill

- `/v1/usage` today: calls PENDING, errors PENDING, fallbacks PENDING, cost Rs PENDING.
- Average per answered question: Rs PENDING (my Day 1 target: under Rs 0.50).

### One thing that went wrong today, and how I fixed it

PENDING — record the actual D08 issue and fix.

---

## D09 · Prompt engineering and structured extraction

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

Result: **5 passed**.

### Overall non-integration tests

Original recorded result:

```powershell
uv run pytest -q --ignore=tests/integration
```

Result: **41 passed**.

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

## D10 · Queue and worker

### Queue and ingestion report

- Report script: `scripts/ingest_report.py`
- Report output: `docs/INGEST_REPORT.md`
- Database used for the corrected report: local Docker PostgreSQL database `app`, port `5433`.
- First report-generation attempt used the wrong database and showed zero documents and pages.
- The database connection was corrected using:

```powershell
# Set DATABASE_URL locally to the Docker PostgreSQL database; do not store credentials in NOTES.md.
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

The 20-item worker kill/restart recovery test is **not yet verified**.

- Queued: 20. At the kill: queued PENDING, running PENDING, done PENDING, failed PENDING.
- After the new worker: done PENDING + skipped PENDING + failed PENDING = PENDING (must be 20).
- Documents in the database: PENDING, different IDs: PENDING (must be equal).
- The interrupted items came back after PENDING seconds. Why that long: PENDING.
- Why nothing was doubled (one sentence, in my own words): PENDING.

Earlier worker kill/restart activity was performed, but it did not establish the complete 20-item recovery test.

### Dead-letter list

| Stage (parse / extract / download / gave up) | Items | What I did |
|---|---:|---|
| Extract | 3 | Recorded extraction failures for investigation |
| Gave up | 2 | Recorded items that reached the retry limit |
| Parse | 1 | Recorded the parsing failure |
| **Total** | **6** | **Dead-letter items reported by the ingestion report** |

### Live ingestion

- PassportPal on Render: PENDING of 5 documents done, PENDING failed. The reasons: PENDING.
- A request without the token gets status PENDING — verify on the deployed application.
- Live service URL: https://passportpal.onrender.com
- Render deployment: succeeded and marked Live.
- `/health`: HTTP 200; production health response returned `status: ok`.
- `/ready`: `status: not_ready`; database check returned `false`.
- Production database readiness and live ingestion are not yet verified.

### Week 2 against Monday's estimate

- `docs/CAPACITY.md` said: PENDING pages, PENDING tokens.
- `docs/INGEST

## D11 · Chunking: two strategies

<!-- chunks:start -->
| | fixed | structure |
|---|---|---|
| Documents | 1 | 1 |
| Chunks | 1 | 1 |
| Parents (bigger context) | 0 | 0 |
| Tokens in all chunks | 17 | 17 |
| Smallest | 17 | 17 |
| 10% are below | 17 | 17 |
| Median | 17 | 17 |
| 90% are below | 17 | 17 |
| Largest | 17 | 17 |
| Tiny (under 20 tokens) | 1 | 1 |
| Over the limit | 0 | 0 |
| Exact duplicates | 0 | 0 |
| Document with most chunks | Fever Guidelines (100%) | Fever Guidelines (100%) |
| of kind `text` | 1 | 1 |

Chunk limit: 400 tokens. Histogram (tokens: chunks):

```
fixed
       0-49 ############################## 1
      50-99                                0
    100-199                                0
    200-299                                0
    300-399                                0
    400-599                                0
    600-999                                0
      1000+                                0
structure
       0-49 ############################## 1
      50-99                                0
    100-199                                0
    200-299                                0
    300-399                                0
    400-599                                0
    600-999                                0
      1000+                                0
```
<!-- chunks:end -->
## D11 · My decision

### Spot checks (5 per strategy, seed 11)

For each chunk: could it answer a question on its own?

| # | Strategy | Document, page | Tokens | Makes sense alone? | Problem |
|---|---|---|---:|---|---|
| 1 | structure | Fever Guidelines, page 1 | 17 | Yes, for the dengue guidance shown | Only one small chunk available |
| 2 | structure | Not available | — | Not evaluated | No additional chunks |
| 3 | structure | Not available | — | Not evaluated | No additional chunks |
| 4 | structure | Not available | — | Not evaluated | No additional chunks |
| 5 | structure | Not available | — | Not evaluated | No additional chunks |
| 6 | fixed | Fever Guidelines, page 1 | 17 | Yes, for the dengue guidance shown | Only one small chunk available |
| 7 | fixed | Not available | — | Not evaluated | No additional chunks |
| 8 | fixed | Not available | — | Not evaluated | No additional chunks |
| 9 | fixed | Not available | — | Not evaluated | No additional chunks |
| 10 | fixed | Not available | — | Not evaluated | No additional chunks |

### Chunking statistics

| Metric | Fixed | Structure |
|---|---:|---:|
| Documents | 1 | 1 |
| Chunks | 1 | 1 |
| Total tokens | 17 | 17 |
| Median tokens | 17 | 17 |
| Over the 400-token limit | 0 | 0 |
| Tiny chunks (under 20 tokens) | 1 | 1 |
| Exact duplicates | 0 | 0 |

### Question 1: Proof of address

Question: "What documents are accepted as proof of address for a fresh passport?"

- Structure chunk: Not found in the inspected Fever Guidelines document.
- Fixed chunk: Not found in the inspected Fever Guidelines document.
- Preferred chunk: Cannot determine because the required passport proof-of-address content is not present in the inspected corpus.

### My decision

- I retain **structure** as the provisional strategy because it preserves section headings and document context in the inspected chunk. However, there is not enough corpus data to establish that it performs better than fixed chunking.
- Chunk size: **400 tokens**, because it is the configured maximum and provides room for useful context while keeping chunks manageable.
- Overlap: **60 tokens**, as configured, pending validation with a longer document.

### One thing that went wrong today, and how I fixed it

The corpus contained only one small document with 17 tokens. Both strategies therefore produced only one chunk, which was insufficient for five spot checks per strategy or a meaningful comparison.

I inspected the generated chunks using `chunk_stats.py --spot 5` and checked the statistics. I identified that the corpus needs more representative documents before the chunking strategies can be fully evaluated.

**Status:** Chunk generation and inspection scripts run successfully. Full chunk-quality evaluation is pending a larger corpus.
