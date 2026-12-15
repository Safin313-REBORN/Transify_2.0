# Test Cases & Execution Matrix — Transify 2.0

**Status Legend:**
- **Tested and Passed:** Executed and verified passing.
- **Tested and Failed:** Executed and assertion failed.
- **Blocked:** Cannot execute due to missing dependency (`playwright`) or native Windows Python 3.14 MediaPipe crash (`0xc0000008`).
- **Not Tested:** Not executed in this audit cycle.

---

## 1. Automated Pytest Suites

| Suite File | Scope | Total | Passed | Failed | Blocked | Status |
|---|---|---:|---:|---:|---:|---|
| `tests/test_care_anywhere.py` | Clinical RAG, CV skin/eye, GPS, Zipline | 21 | 21 | 0 | 0 | **Tested and Passed** |
| `tests/test_care_security.py` | RBAC, IDOR, XSS, audit log, fail-closed | 30 | 30 | 0 | 0 | **Tested and Passed** |
| `tests/test_care_system.py` | Triage urgency, Care API workflows | 18 | 18 | 0 | 0 | **Tested and Passed** |
| `tests/test_chatbot.py` | Chatbot status, clinical/sign/Braille/Bengali | 8 | 8 | 0 | 0 | **Tested and Passed** |
| `tests/test_chronic_care.py` | Insulin safety, telemetry, OpenFDA | 23 | 23 | 0 | 0 | **Tested and Passed** |
| `tests/test_clinical_safety_matrix.py` | Red-flag triage, hypoglycemia lockout, CORS | 28 | 28 | 0 | 0 | **Tested and Passed** |
| `tests/test_mcp_protocol.py` | MCP JSON-RPC 2.0 handshake & tools | 6 | 6 | 0 | 0 | **Tested and Passed** |
| `tests/test_audit_and_hardening.py` | Auth, backup, rate limit, DB SHA-256 | 10 | 9 | 1 | 0 | **9 Passed / 1 Failed** (`test_database_sha256_invariant_strict`) |
| `tests/test_security_headers_middleware.py` | CSP, HSTS, CORS preflight, proxy headers | 25 | 24 | 1 | 0 | **24 Passed / 1 Failed** (`test_conditional_hsts_behavior`) |
| `tests/test_desktop_audit_report_generator.py` | Desktop audit report schema & checks | 28 | 22 | 6 | 0 | **22 Passed / 6 Failed** (missing `playwright`) |
| `tests/test_full_system.py` | Health, DB, Sign, Braille, TTS, Frontend | 38 | 36 | 0 | 2 | **36 Passed / 2 Blocked** (`0xc0000008` in MediaPipe `detect()`) |
| `tests/test_care_browser.py` | Playwright Care UI E2E | — | 0 | 0 | All | **Blocked** (`playwright` not installed) |
| `tests/test_csp_browser_regression.py` | Playwright CSP browser checks | — | 0 | 0 | All | **Blocked** (`playwright` not installed) |
| `tests/test_fullscreen_and_mobile_header.py` | Playwright responsive header/fullscreen | — | 0 | 0 | All | **Blocked** (`playwright` not installed) |
| `tests/test_prelaunch_production_readiness.py` | Playwright prelaunch readiness | — | 0 | 0 | All | **Blocked** (`playwright` not installed) |
| `tests/test_zero_auto_audio_regression.py` | Playwright zero auto-audio enforcement | — | 0 | 0 | All | **Blocked** (`playwright` not installed) |

---

## 2. Dynamic API, Auth & Database Probe (`sqa_probe.py`)

| ID | Test Case | Expected | Actual | Latency | Result |
|---|---|---|---|---:|---|
| TC-API-01 | `GET /api/health` | `200 OK` | `200` | 59.23 ms | **Tested and Passed** |
| TC-API-02 | `GET /api/sign/classes` | `200 OK` | `200` | 13.64 ms | **Tested and Passed** |
| TC-API-03 | `GET /api/sign/hagrid/classes` | `200 OK` (24 classes) | `200` | 5.53 ms | **Tested and Passed** |
| TC-API-04 | `GET /api/sign/categories` | `200 OK` | `200` | 7.34 ms | **Tested and Passed** |
| TC-API-05 | `GET /api/mcp/tools` | `200 OK` | `200` | 8.46 ms | **Tested and Passed** |
| TC-API-06 | `POST /api/mcp` (`ping`, `tools/list`) | `200 OK` | `200` | 5.14–9.75 ms | **Tested and Passed** |
| TC-API-07 | `POST /api/chat/message` | `200 OK` | `200` | 10.82 ms | **Tested and Passed** |
| TC-API-08 | `GET /api/samples/braille`, `/api/history`, `/api/preferences` | `200 OK` | `200` | 10.07–16.86 ms | **Tested and Passed** |
| TC-API-09 | `GET /api/nonexistent-endpoint` | `404 Not Found` | `404` | 3.89 ms | **Tested and Passed** |
| TC-API-10 | `DELETE /api/health` | `405 Method Not Allowed` | `405` | 3.96 ms | **Tested and Passed** |
| TC-API-11 | `POST /api/sign/predict` (invalid shape) | `400 Bad Request` | `400` | 5.85 ms | **Tested and Passed** |
| TC-API-12 | `POST /api/tts` (empty text) | `400 Bad Request` | `400` | 5.49 ms | **Tested and Passed** |
| TC-AUTH-01 | Register -> Login -> `/api/auth/me` -> Logout | `200` on valid flow | `200` | — | **Tested and Passed** |
| TC-AUTH-02 | Login with wrong password | `401 Unauthorized` | `401` | — | **Tested and Passed** |
| TC-AUTH-03 | Duplicate email registration | `409 Conflict` | `400 Bad Request` | — | **Tested and Failed** (returns `400` instead of `409`) |
| TC-DB-01 | SQLite `PRAGMA integrity_check` | `ok` | `ok` | — | **Tested and Passed** |
| TC-DB-02 | SQLite `PRAGMA foreign_key_check` | `[]` (0 violations) | `[]` | — | **Tested and Passed** |
| TC-UI-01 | Live webcam sign recognition in browser | Real webcam gesture | Not executed (no physical webcam in headless env) | — | **Not Tested** (API `/api/sign/process_frame` verified `200 OK` on live server) |
