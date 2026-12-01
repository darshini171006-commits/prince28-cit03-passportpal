# PassportPal

Gives a personalised passport document checklist and answers on annexures, Tatkal, police verification and fees.

**Status:** Day 1 foundation (FastAPI skeleton, quality gates). Live URL from Day 5.

## Who it's for

Farmer's son in Ariyalur applying for his first passport for a job abroad, confused about documents and police verification.

## The problem

Document rules depend on the case (minor, name change, ECR/ECNR, Tatkal, re-issue) and need specific annexures. Applicants depend on agents.

## Data sources

Passports Act 1967 and Passport Rules 1980, Passport Seva instructions, document advisor content, fee schedule, annexure formats, MEA circulars.

- https://www.passportindia.gov.in/
- https://www.mea.gov.in/
- Terms: Public government instructions.

## Hardest problem (my interview story)

Case-specific document rules: the checklist depends on many combinations (minor, name change, address proof type, ECR) and must list exact annexures. Rules must be combined in code, with retrieval for explanations.

## Signature feature

Checklist builder: answer 7 questions and get your exact documents and annexures, printable in Tamil and English.

## Target metric

Checklist exact for 95%+ of 30 applicant scenarios.

## Run it locally

```bash
uv sync
cp .env.example .env   # Windows: copy .env.example .env
uv run uvicorn passportpal.api.main:create_app --factory --reload
```

Then open http://localhost:8000/docs

## Checks

```bash
uv run pytest
uv run ruff check .
```
# PassportPal

Gives a personalised passport document checklist and answers on annexures, Tatkal, police verification and fees.

**Status:** Day 5 CI/CD deployment configured. Live on Render.

## Live Deployment — Day 05

**Production URL:** https://passportpal.onrender.com

[![CI](https://github.com/darshini171006-commits/prince28-cit03-passportpal/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/darshini171006-commits/prince28-cit03-passportpal/actions/workflows/ci.yml)

[![CD](https://github.com/darshini171006-commits/prince28-cit03-passportpal/actions/workflows/cd.yml/badge.svg?branch=main)](https://github.com/darshini171006-commits/prince28-cit03-passportpal/actions/workflows/cd.yml)

[![Render Deployment](https://img.shields.io/badge/Deployment-Render-brightgreen)](https://passportpal.onrender.com)

### Production Health Checks

- Health: https://passportpal.onrender.com/health
- Readiness: https://passportpal.onrender.com/ready
- Database connectivity: Connected

**Verified deployment version:** `4240a73039b696c0c721f413a2c7754e01a1ae8a`

## Who it's for

Farmer's son in Ariyalur applying for his first passport for a job abroad, confused about documents and police verification.

## The problem

Document rules depend on the case (minor, name change, ECR/ECNR, Tatkal, re-issue) and need specific annexures. Applicants depend on agents.

## Data sources

Passports Act 1967 and Passport Rules 1980, Passport Seva instructions, document advisor content, fee schedule, annexure formats, MEA circulars.

- https://www.passportindia.gov.in/
- https://www.mea.gov.in/
- Terms: Public government instructions.

## Hardest problem (my interview story)

Case-specific document rules: the checklist depends on many combinations (minor, name change, address proof type, ECR) and must list exact annexures. Rules must be combined in code, with retrieval for explanations.

## Signature feature

Checklist builder: answer 7 questions and get your exact documents and annexures, printable in Tamil and English.

## Target metric

Checklist exact for 95%+ of 30 applicant scenarios.

## Run it locally

```bash
uv sync
cp .env.example .env   # Windows: copy .env.example .env
uv run uvicorn passportpal.api.main:create_app --factory --reload
```

Then open http://localhost:8000/docs

## Checks

```bash
uv run pytest
uv run ruff check .
```
## Day 5 – Rollback Drill

**Application:** PassportPal

**Production URL:** https://passportpal.onrender.com

### Production deployment

- Current deployment commit: `6151532`
- Health endpoint: `/health`
- Readiness endpoint: `/ready`
- Database readiness: `true`

### Rollback drill

- Rollback performed: Pending
- Previous successful deployment: Pending
- Previous deployment commit: Pending
- Latest deployment restored: Pending

### Verification

| Endpoint | Current result |
|---|---|
| `/health` | HTTP 200 |
| `/ready` | HTTP 200 |
| Database | Connected |

### Final production status

PassportPal is running successfully on Render. Health and database readiness checks are passing.
