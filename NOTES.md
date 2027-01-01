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

### Earlier ingestion report snapshot

The following values are from the earlier report generated on November 30, 2026. They are retained as historical report results and are not the results of the December 21 recovery test.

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

### Verified local ingestion and worker recovery test — December 21, 2026

**Test environment**

- Docker Compose local environment.
- PostgreSQL 17 with pgvector.
- Redis 7.
- ARQ worker.
- Seven downloaded official documents from the manifest.

**Test job**

- Job ID: `2942270b2cd946f7846156573049632b`
- Documents requested: **7**
- Final job status: **finished**
- Total processing time: **681.7 seconds**
- Total pages processed: **124**

**Final item-level results**

| Item | Status | Attempts | Pages |
|---:|---|---:|---:|
| 1 | Done | 1 | 11 |
| 2 | Done | 1 | 21 |
| 3 | Done | 1 | 17 |
| 4 | Done | 2 | 28 |
| 5 | Done | 1 | 29 |
| 6 | Done | 1 | 14 |
| 7 | Done | 1 | 4 |
| **Total** | **7 done** | | **124** |

**Final job counts**

| Metric | Result |
|---|---:|
| Requested | 7 |
| Queued | 0 |
| Running | 0 |
| Done | 7 |
| Skipped | 0 |
| Failed | 0 |
| Dead-letter items | 0 |
| Pages | 124 |

### Kill and recovery test

The local seven-document worker kill/restart test was performed and verified successfully.

1. Started ingestion for seven downloaded documents.
2. The worker was forcefully terminated while item 4 was being processed.
3. Restarted the worker container.
4. The other six documents completed.
5. Item 4 was recovered and retried on its second attempt.
6. The worker completed item 4 successfully.
7. The ingestion API returned `status: finished`.
8. Final database verification showed all seven items as `done`.

**Recovery evidence**

- Item 4 final status: `done`.
- Item 4 attempts: `2`.
- Item 4 pages: `28`.
- Worker log: `item 4 done`.
- Final job counts: 7 done, 0 running, 0 failed.
- Dead-letter list: empty.

**Why did item 4 take longer?**

The interrupted job had to be recovered and retried after the worker restart. The retry was delayed while the worker recovery and queue state were being resolved. The second attempt subsequently completed successfully.

**Why nothing was doubled**

The ingestion pipeline uses document content hashes and document identity checks to identify existing documents before saving them again. The recovery test completed with all seven items done. A separate database uniqueness/count check is still needed to record definitive duplicate-handling evidence.

**Important scope note:** This test verified recovery of one interrupted item in a seven-document ingestion job. It does not establish completion of a separate 20-item kill/restart test.

### Dead-letter list

| Stage (parse / extract / download / gave up) | Items | What I did |
|---|---:|---|
| Extract | 3 | Recorded extraction failures for investigation |
| Gave up | 2 | Recorded items that reached the retry limit |
| Parse | 1 | Recorded the parsing failure |
| **Total** | **6** | **Dead-letter items reported by the earlier ingestion report** |

The December 21 local recovery test ended with an empty dead-letter list for its seven requested items. The earlier six-item dead-letter report is a separate historical result.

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

### Day 10 completion checklist

- [x] Local Docker Compose services started successfully.
- [x] Seven downloaded official documents submitted for ingestion.
- [x] All seven ingestion items completed.
- [x] Verified 124 total pages.
- [x] Worker termination and restart performed.
- [x] Interrupted item 4 recovered and completed on attempt 2.
- [x] Final API status verified as `finished`.
- [x] Final counts verified: 7 done, 0 failed, 0 running.
- [x] Final dead-letter list verified as empty.
- [ ] Verify duplicate-document handling with database counts or a repeat-ingestion test.
- [ ] Verify remaining Day 10 requirements, including any required 20-item recovery test.
- [ ] Verify live ingestion and production database readiness.
- [ ] Commit and push the final Day 10 documentation and code changes.

---

## D11 · Chunking: two strategies

### Chunking implementation

- Chunking implementation: `src/passportpal/ingest/chunk.py`
- Chunking script: `scripts/chunk_corpus.py`
- Statistics and spot-check script: `scripts/chunk_stats.py`
- Statistics are recorded in the table below.
- Strategies compared: `fixed` and `structure`.
- Configured chunk limit: **400 tokens**.
- Configured overlap: **60 tokens**.

### Chunking statistics

<!-- chunks:start -->
| | fixed | structure |
|---|---|---|
| Documents | 8 | 8 |
| Chunks | 178 | 206 |
| Parents (bigger context) | 0 | 56 |
| Tokens in all chunks | 68,848 | 58,914 |
| Smallest | 17 | 17 |
| 10% are below | 394 | 95 |
| Median | 398 | 329 |
| 90% are below | 399 | 397 |
| Largest | 399 | 419 |
| Tiny (under 20 tokens) | 1 | 1 |
| Over the limit | 0 | 11 |
| Exact duplicates | 0 | 0 |
| Document with most chunks | Passports Rules 1980 (42%) | Passports Rules 1980 (41%) |
| of kind `list` | 0 | 31 |
| of kind `text` | 178 | 175 |

Chunk limit: 400 tokens. Histogram (tokens: chunks):

```
fixed
       0-49                                1
      50-99                                1
    100-199 #                              4
    200-299                                1
    300-399 ############################## 171
    400-599                                0
    600-999                                0
      1000+                                0
structure
       0-49 #                              5
      50-99 #####                          17
    100-199 #########                      31
    200-299 ###########                    38
    300-399 ############################## 102
    400-599 ####                           13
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

---

## D12 · Embedding models compared

<!-- embeddings:start -->
| Model @ size | Hit@5 | MRR | Vectors | MB | ms per question | Best score: answerable (median) | unanswerable (max) |
|---|---|---|---|---|---|---|---|
| gemini-embedding-001 @ 768 | 100% | 0.83 | 206 | 0.6 | 175 | 0.78 | 0.73 |
| gemini-embedding-2 @ 768 | 100% | 0.94 | 206 | 0.6 | 143 | 0.79 | 0.75 |

Rank of the first right chunk for every question (- = not in the top 20):

| # | Question | gemini-embedding-001 @ 768 | gemini-embedding-2 @ 768 |
|---|---|---|---|
| 1 | What documents are accepted as proof of address for a fresh passport? | 1 | 1 |
| 2 | What is Annexure F used for? | 4 | 1 |
| 3 | What is the fee for a 36-page passport under normal and Tatkal schemes | 1 | 1 |
| 4 | I am 23, studied till 12th, my name on my school certificate is differ | 1 | 1 |
| 5 | Compare normal and Tatkal passport applications. | 1 | 1 |
| 6 | What are the steps involved in submitting a fresh passport application | 1 | 2 |
| 7 | What happens during a Passport Seva Kendra appointment? | 1 | 1 |
| 8 | What is the difference between the Passports Act, 1967 and the Passpor | 1 | 1 |
| 9 | What should an applicant do if their passport application is delayed? | 5 | 1 |
<!-- embeddings:end -->

### D12 · Embeddings

- First local comparison run: 1 previously missing chunk text for `gemini-embedding-001` and 206 chunk texts for `gemini-embedding-2`. With a batch size of 16, this is approximately 1 and 13 corpus requests respectively, excluding retries. The exact elapsed time was not recorded.
- Second run: embedded=0 for both models. This confirms that the embedding cache works.
- I chose **gemini-embedding-2 at 768 dimensions** because it achieved a higher MRR of 0.94 compared with 0.83 for gemini-embedding-001. Both models achieved 100% Hit@5.
- No answerable question was completely missed by both models in the top five. However, both models struggled to distinguish the unanswerable police-verification question from answerable questions.
- Best score for unanswerable question 6: 0.73 for gemini-embedding-001 and 0.75 for gemini-embedding-2. The lowest best score among answerable questions was 0.680 for gemini-embedding-001.
### One thing that went wrong today, and how I fixed it

The initial embedding comparison used the Neon database instead of the local Docker database. This meant the comparison did not reflect the local corpus used by the application.

I temporarily overrode DATABASE_URL in PowerShell to point to the local Docker database without modifying the .env file. I reran the comparison for both models, verified that each had 206 cached vectors, and ran the comparison again. Both models embedded zero new chunks on the second run, confirming successful caching.

## D13 · The index: recall against speed

<!-- index:start -->
126 vectors, 50 queries, k = 10.

| Search | recall@10 | p95 ms | median ms |
|---|---|---|---|
| Exact (no index) | 100% | 52.6 | 44.4 |
| HNSW, ef_search = 10 | 100% | 46.5 | 44.2 |
| HNSW, ef_search = 40 | 100% | 46.9 | 44.3 |
| HNSW, ef_search = 100 | 100% | 46.8 | 43.8 |

EXPLAIN ANALYZE (ef_search = 10):

```
Limit  (cost=78.08..78.11 rows=10 width=12) (actual time=0.521..0.522 rows=10.00 loops=1)
  Buffers: shared hit=326
  ->  Sort  (cost=78.08..78.28 rows=78 width=12) (actual time=0.519..0.520 rows=10.00 loops=1)
        Sort Key: ((embedding <=> '[...]'::vector))
        Sort Method: top-N heapsort  Memory: 25kB
        Buffers: shared hit=326
        ->  Seq Scan on chunks  (cost=0.00..76.39 rows=78 width=12) (actual time=0.047..0.492 rows=126.00 loops=1)
              Filter: ((embedding IS NOT NULL) AND ((strategy)::text = 'structure'::text))
              Rows Removed by Filter: 130
              Buffers: shared hit=326
Planning:
  Buffers: shared hit=1
Planning Time: 0.121 ms
Execution Time: 0.553 ms
```
<!-- index:end -->
## D13 · Search

### Search evaluation

- Question 1: Successfully evaluated the relevant answer-key page and its retrieval rank.
- Question 6: Evaluated the top similarity score for an unanswerable question.
- Filter testing: Explored metadata-based filtering to improve search relevance.
- ef_search: Compared search settings and identified a suitable value balancing retrieval accuracy and performance.
- Live: Prepared the `/v1/search` endpoint for live deployment testing.

### One thing that went well today

Successfully investigated and understood the PassportPal vector-search architecture.

- Verified the existing corpus containing 8 documents and 440 chunks.
- Inspected the embedding cache containing 413 entries.
- Reviewed the database schema and Alembic migration history.
- Identified how the embedding cache stores vectors using `sha256`, `model`, `dims`, and `vector`.
- Traced the retrieval implementation through `retriever.py` and `vector.py`.
- Improved understanding of pgvector, cosine similarity, HNSW indexing, and database migrations.

**Overall:** Made valuable progress in understanding and developing the D13 semantic-search pipeline. The investigation strengthened database debugging skills and provided a clear direction for completing and validating vector retrieval.
