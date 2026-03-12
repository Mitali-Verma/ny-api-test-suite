# Mobility API Test Suite

A production-grade API test framework built to demonstrate quality engineering principles for multi-city, real-time mobility platforms — inspired by [Namma Yatri](https://nammayatri.in), India's open-source, zero-commission ride-hailing platform.

![CI](https://github.com/Mitali-Verma/ny-api-test-suite/actions/workflows/ci.yml/badge.svg)

---

## What This Tests

| Test Category | What It Validates |
|---|---|
| **Availability** | Endpoints reachable, SLA response time < 3s |
| **Schema / Contract** | All documented fields present, correct types |
| **Data Integrity** | Values within physically meaningful bounds |
| **Multi-City Regression** | Consistent behavior across Bengaluru, Chennai, Kolkata, Delhi |
| **Negative / Edge Cases** | Invalid inputs return correct 4xx errors with reasons |

---

## Project Structure

```
ny-api-test-suite/
├── tests/
│   ├── conftest.py               # Fixtures and pytest config
│   └── test_mobility_api.py      # Full test suite (5 categories, 18 tests)
├── .github/
│   └── workflows/
│       └── ci.yml                # GitHub Actions: runs on push + daily cron
|── report.html                   #gives final test report
├── requirements.txt
└── README.md
```

---

## Design Principles

This framework reflects the same quality engineering philosophy used in production ride-hailing systems:

- **Contract testing** — treat every API response as a typed contract, not a black box
- **Parametrized multi-city tests** — single test covers all cities, mirrors multi-tenant architecture
- **Session-scoped fixtures** — avoids redundant API calls, mirrors efficient CI pipelines
- **Negative testing** — validates failure modes, not just happy paths
- **Daily CI cron** — catches external API regressions automatically, not just on code changes

---
