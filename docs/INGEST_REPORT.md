# Day 10 – Ingestion Report

## Worker Ingestion and Recovery Test

**Test date:** 21 December 2026
**Environment:** Local Docker Compose

### Test Configuration
- Documents submitted: 7
- Worker: ARQ
- Database: PostgreSQL 17 with pgvector
- Queue: Redis
- Worker recovery tested using forced termination and restart.

### Final Ingestion Results

| Metric | Result |
|---|---:|
| Documents requested | 7 |
| Documents completed | 7 |
| Documents skipped | 0 |
| Documents failed | 0 |
| Documents running | 0 |
| Total pages processed | 124 |
| Dead-letter items | 0 |
| Total processing time | 681.7 seconds |

### Item-Level Results

| Item | Status | Attempts | Pages |
|---:|---|---:|---:|
| 1 | Done | 1 | 11 |
| 2 | Done | 1 | 21 |
| 3 | Done | 1 | 17 |
| 4 | Done | 2 | 28 |
| 5 | Done | 1 | 29 |
| 6 | Done | 1 | 14 |
| 7 | Done | 1 | 4 |
| **Total** | **7 Done** | | **124** |

### Worker Kill and Recovery Test

1. Started ingestion for seven downloaded documents.
2. Forcefully terminated the worker during processing.
3. Restarted the worker container.
4. Verified that the unfinished item was retried.
5. Item 4 completed successfully on its second attempt.
6. Verified that all seven documents completed successfully.

### Final API Verification

- Job ID: `2942270b2cd946f7846156573049632b`
- Status: `finished`
- Requested: 7
- Done: 7
- Failed: 0
- Running: 0
- Pages: 124
- Dead letter: Empty

### Conclusion

The local ingestion test completed successfully. All seven documents were processed, including recovery of the interrupted item after worker restart. No failed or dead-letter items remained at the final verification.