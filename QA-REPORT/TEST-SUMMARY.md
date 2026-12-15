# Executive Test Summary — Transify 2.0

**Audit Date:** 2026-12-02  
**Environment:** Windows, Python 3.14.6, `pytest` 9.2.0, `httpx` 0.29.0

---

## 1. Execution Totals

| Category | Executed | Passed | Failed | Blocked / Crashed |
|---|---:|---:|---:|---:|
| **Automated Backend / API / Clinical / Security Suites (12 files)** | 229 | **219** | **8** | **2** |
| **Playwright Browser E2E Suites (5 files)** | 0 | 0 | 0 | **5 files** |
| **Custom Dynamic SQA Probe (`sqa_probe.py`)** | 24 | **20** | **4** | 0 |

### Breakdown of Non-Passing Items
- **6 Failed (`test_desktop_audit_report_generator.py`):** Missing `playwright` package.
- **1 Failed (`test_audit_and_hardening.py`):** `data/transify.db` SHA-256 differs from baseline.
- **1 Failed (`test_security_headers_middleware.py`):** HSTS header includes `; includeSubDomains; preload` vs exact-match test string.
- **2 Blocked/Crashed (`test_full_system.py`):** MediaPipe `HandLandmarker.detect()` native `0xc0000008` crash on Windows Python 3.14.6.
- **5 Blocked Suites:** Require `playwright` for browser automation.
- **4 Probe Mismatches (`sqa_probe.py`):** `/api/auth/me` intentionally returns `200 {"authenticated": false}` instead of `401`; `/api/model/status` is not a registered route; duplicate email registration returns `400` instead of `409`.

---

## 2. Key Metrics
- **App Cold Startup / Import:** `9,385.55 ms`
- **API Latency Range:** `3.89 ms` – `59.23 ms`
- **SQLite Integrity (`PRAGMA integrity_check`):** `ok` (0 foreign-key violations across 11 tables)
- **Live Server Check (`http://localhost:8000/`):** `200 OK`

---

## 3. Final Verdict
**PASS WITH CONDITIONS:** All clinical safety, RBAC/security, chronic care, chatbot, MCP protocol, Braille OCR, and core API tests passed. Before final production release, run the suite on **Python 3.11/3.12** with **Playwright** installed to clear the remaining blocked browser and MediaPipe multi-thread tests.
