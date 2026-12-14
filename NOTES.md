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

### Live extraction execution

- Function: `extract_fields()`
- Prompt: `prompts/extract_v1.md`
- Provider: Configured LLM gateway (Gemini/Groq provider configuration).
- Input: A sample describing a new passport application, Aadhaar card, Annexure E, a Rs. 1500 fee, and the requirement for the applicant to attend the appointment.
- Result: **Successful** — the live extraction function returned all five fields and the validation assertions passed.
- Extracted fields:
  - `case_type`: `new passport`
  - `document`: `Aadhaar card`
  - `annexure`: `E`
  - `fee`: `Rs. 1500`
  - `condition`: `applicant must be present at the appointment`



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
- `docs/INGEST_REPORT.md` records the actual ingestion report.

---

## D11 · Chunking: two strategies

### Chunking implementation

- Chunking implementation: `src/passportpal/ingest/chunk.py`
- Chunking script: `scripts/chunk_corpus.py`
- Statistics and spot-check script: `scripts/chunk_stats.py`
- Statistics are recorded between `<!-- chunks:start -->` and `<!-- chunks:end -->`.
- Strategies compared: `fixed` and `structure`.
- Configured chunk limit: **400 tokens**.
- Configured overlap: **60 tokens**.

### Chunking statistics

<!-- chunks:start -->
| Metric | Fixed | Structure |
|---|---:|---:|
| Documents | 5 | 5 |
| Chunks | 97 | 115 |
| Parents (bigger context) | 0 | 31 |
| Tokens in all chunks | 37,534 | 32,090 |
| Smallest | 80 | 41 |
| 10% are below | 393 | 82 |
| Median | 398 | 310 |
| 90% are below | 399 | 399 |
| Largest | 399 | 419 |
| Tiny (under 20 tokens) | 0 | 0 |
| Over the limit | 0 | 9 |
| Exact duplicates | 0 | 0 |
| Document with most chunks | Application Form Instruction Booklet (57%) | Application Form Instruction Booklet (53%) |
| Chunks of kind `list` | 0 | 10 |
| Chunks of kind `text` | 97 | 105 |

Chunk limit: 400 tokens.

Histogram (tokens: chunks):

```text
fixed
       0-49                                0
      50-99                                1
    100-199 #                              2
    200-299                                1
    300-399 ############################## 93
    400-599                                0
    600-999                                0
      1000+                                0

structure
       0-49 ##                             3
      50-99 #######                        11
    100-199 ############                   20
    200-299 ############                   20
    300-399 ############################## 50
    400-599 #######                        11
    600-999                                0
      1000+                                0
```
<!-- chunks:end -->
### Spot checks (5 per strategy, seed 11)

Commands:

```powershell
uv run python scripts/chunk_stats.py --spot 5 --strategy structure --seed 11 |
    Tee-Object docs/evidence/day11-structure-spots.txt

uv run python scripts/chunk_stats.py --spot 5 --strategy fixed --seed 11 |
    Tee-Object docs/evidence/day11-fixed-spots.txt
```

Five samples were inspected for each strategy.

| # | Strategy | Document | Page | Tokens | Observation |
|---|---|---|---:|---:|---|
| 1 | Structure | Application Form Instruction Booklet | 15 | 394 | Contains a useful list of identity documents; surrounding context should be checked |
| 2 | Structure | Application Form Instruction Booklet | 19 | 394 | Form fields and employer information; weak standalone context |
| 3 | Structure | Passports Act, 1967 | 10 | 199 | Section 13 heading and arrest provisions are preserved |
| 4 | Structure | Passports Act, 1967 | 12 | 388 | Section 24 heading and rule-making provisions are preserved |
| 5 | Structure | Passports Act, 1967 | 12 | 363 | Continues the rule-making provisions from the previous chunk |
| 6 | Fixed | Application Form Instruction Booklet | 16 | 399 | Contains Tatkaal fee and application-location information |
| 7 | Fixed | Application Form Instruction Booklet | 17 | 395 | Contains minor-applicant declaration information |
| 8 | Fixed | Application Form Instruction Booklet | 19 | 399 | Contains employer and applicant form information |
| 9 | Fixed | Steps to Submit an Application at PSK | 9 | 387 | Contains application verification and granting steps |
| 10 | Fixed | Passports Act, 1967 | 2 | 398 | Contains definitions and passport requirements |

Full sample outputs are saved in:

- `docs/evidence/day11-structure-spots.txt`
- `docs/evidence/day11-fixed-spots.txt`

### Quality observations

- Structure chunking preserves useful section headings and document context in several samples.
- Fixed chunking provides consistently sized chunks but can start or end in the middle of a sentence or section.
- Some PDF-extracted text contains formatting artifacts, including joined words such as `areasonable` and `withoutunnecessarydelay`.
- Form-heavy pages are less useful as standalone chunks.
- Some related statutory provisions are distributed across consecutive structure chunks.
- Manual inspection is necessary because chunk statistics alone cannot establish retrieval quality.

### Question 1: Proof of address

Question: "What documents are accepted as proof of address for a fresh passport?"

The sampled Application Form Instruction Booklet chunk on page 15 contains a list of documents, including Aadhaar, EPIC, PAN, bank passbook and ration card. The surrounding heading and official instructions must be checked before treating this as the definitive proof-of-address list.

### My decision

- I retain **structure** as the provisional preferred strategy because it preserves useful section headings and document context.
- Fixed chunking produces 97 chunks, all within the configured 400-token limit.
- Structure chunking produces 115 chunks and 31 parent chunks.
- Nine structure chunks exceed the 400-token limit. This is a trade-off when keeping document structures intact.
- Chunk size: **400 tokens**.
- Overlap: **60 tokens**.
- Structure is my provisional choice, not a proven winner. Retrieval-quality testing is still required.

### One thing that went wrong today, and how I fixed it

The earlier Day 11 notes contained outdated spot-check results from a one-document, 17-token dataset. Those results did not represent the actual PassportPal corpus.

I reran both chunking strategies with five samples and seed 11. I saved the output to separate evidence files and updated the notes to reflect the actual five-document chunk statistics and manual observations.

**Status:** Both chunking strategies generated successfully. Statistics were recorded, and five samples per strategy were inspected. Reproducible spot-check evidence is saved. Further retrieval-quality evaluation remains necessary.

## D12 · Embedding models compared

<!-- embeddings:start -->
| Model @ size | Hit@5 | MRR | Vectors | MB | ms per question | Best score: answerable (median) | unanswerable (max) |
|---|---|---|---|---|---|---|---|
| gemini-embedding-001 @ 768 | 0% | 0.00 | 0 | 0.0 | 190 | 0.00 | 0.00 |
| gemini-embedding-2 @ 768 | 0% | 0.00 | 0 | 0.0 | 142 | 0.00 | 0.00 |

Rank of the first right chunk for every question (- = not in the top 20):

| # | Question | gemini-embedding-001 @ 768 | gemini-embedding-2 @ 768 |
|---|---|---|---|
| 1 | What documents are accepted as proof of address for a fresh passport? | - | - |
| 2 | What is Annexure F used for? | - | - |
| 3 | What is the fee for a 36-page passport under normal and Tatkal schemes | - | - |
| 4 | I am 23, studied till 12th, my name on my school certificate is differ | - | - |
| 5 | Compare normal and Tatkal passport applications. | - | - |
| 6 | What are the steps involved in submitting a fresh passport application | - | - |
| 7 | What happens during a Passport Seva Kendra appointment? | - | - |
| 8 | What is the difference between the Passports Act, 1967 and the Passpor | - | - |
| 9 | What should an applicant do if their passport application is delayed? | - | - |
<!-- embeddings:end -->

### D12 · Embeddings

- First full run: ___ chunk texts, ___ requests, ___ min. Second run: embedded=___ requests=___ (the cache hit)
- I chose ______ at ___ numbers because ___ (hit@5 ___ against ___ ).
- A question both models got wrong: "___". Why (the chunk, the question, or the model?):
- Best score of my unanswerable question 6: ___ . Lowest best score of an answerable one: ___

### One thing that went wrong today, and how I fixed it
