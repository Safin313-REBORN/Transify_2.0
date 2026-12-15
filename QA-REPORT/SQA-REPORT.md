# Software Quality Assurance (SQA) Report — Transify 2.0

**Audit Date:** 2026-12-02  
**Auditor Role:** Senior Software QA Engineer, Test Architect, Security Tester & Automation Engineer  
**Target Workspace:** `c:\Users\HP\Desktop\Transify_2.0-main`

---

## 1. Project Overview
**Transify 2.0** is a local-first, multi-modal assistive communication and clinical decision-support web platform built with FastAPI and Vanilla JavaScript. It integrates six core modules:
1. **Hand Sign & Gesture Translator (ASL & BdSL):** MediaPipe `HandLandmarker` + HaGRID 24-class gesture classifier + A–Z fingerspelling + 98% Decision Gateway with MCP disambiguation.
2. **Optical Braille Recognition (OBR) & Generator:** ExtraTrees classifier, CLAHE preprocessing, UEB Grade 1 compliance, and `.txt`/`.brf` export.
3. **Speech-to-Text (STT) & Text-to-Speech (TTS):** Web Speech API + backend PCM fallback (`POST /api/tts`) enforcing Zero Auto-Audio.
4. **Transify Care & Clinical Triage:** WHO-guided symptom triage, clinician review portal, Zipline drone dispatch, ChronicCare insulin calculators, and OpenFDA polypharmacy checks.
5. **Multimodal AI Chatbot:** Offline-first assistive knowledge retrieval and training endpoints (`/api/chat/*`).
6. **Model Context Protocol (MCP) Server:** JSON-RPC 2.0 endpoints (`/api/mcp`, `/mcp`, `/api/mcp/tools`).

---

## 2. Technology Stack
- **Backend:** Python 3.14.6 (recommended 3.11/3.12 per `README.md`), FastAPI, Uvicorn, Pydantic v2
- **ML / Computer Vision:** Google MediaPipe (`HandLandmarker`), Scikit-learn, OpenCV (`opencv-python-headless`), NumPy, Pandas, Pillow
- **Security & Auth:** Argon2id (`argon2-cffi`), HttpOnly/SameSite=Lax session cookies, CSRF header (`X-Transify-CSRF`), SQLite-backed login rate limiting
- **Database:** SQLite (`data/transify.db` in production; isolated temp DB in tests)
- **Frontend:** Semantic HTML5 (`src/frontend/index.html`), modular CSS3 (`src/frontend/static/styles.css`), Vanilla ES6+ JS (`app.js`, `care.js`, `motion.js`, `i18n.js`, `boot.js`)
- **Testing:** `pytest` 9.2.0, `httpx` 0.29.0, `FastAPI TestClient` (Playwright not installed in current environment)

---

## 3. Testing Scope
- **In Scope:** Architecture & code audit, REST API contracts, Auth & RBAC lifecycle, SQLite schema & integrity, static security audit, performance/latency benchmarking, bug fixing, and regression testing across all 12 non-Playwright test suites + custom `sqa_probe.py`.
- **Blocked / Out of Scope in Current Environment:** 5 Playwright-based browser E2E test suites (`playwright` package is not installed in the Python 3.14 environment).

---

## 4. Testing Methodology
1. **Static & Structural Audit:** Inspected `src/api/`, `src/database/`, `src/care/`, `src/sign/`, `src/braille/`, `src/chatbot/`, `src/frontend/`, and `tests/`.
2. **Automated Test Execution:** Installed `pytest` and `httpx` (required for `FastAPI TestClient`), fixed Windows `/tmp` path issue in `tests/conftest.py`, and executed all collectable `pytest` suites.
3. **Dynamic API, DB & Latency Probing:** Executed `sqa_probe.py` against `FastAPI TestClient` with an isolated SQLite DB, verifying HTTP status codes, auth lifecycle, `PRAGMA integrity_check`, and `PRAGMA foreign_key_check`.
4. **Defensive Security Audit:** Static scan for dangerous sinks (`eval`, `exec`, `shell=True`), SQL string interpolation, hardcoded secrets, CORS, HSTS, CSRF, and IDOR controls.

---

## 5. Test Environment
- **OS:** Windows (`win32`)
- **Python:** `C:\Python314\python.exe` (Python 3.14.6)
- **Packages Installed During Audit:** `pytest==9.2.0`, `httpx==0.29.0`
- **Live Server Verified:** `python run_server.py --host 0.0.0.0 --port 8000` (`http://localhost:8000/` returning `200 OK`)
- **Configuration Note:** No `.env` file present in workspace; optional keys (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `MCP_SERVER_URL`) unset, so fallback uses built-in local `MCP_UNCERTAINTY_GATE`.

---

## 6. Test Cases and Results
See [TEST-CASES.md](./TEST-CASES.md) for the complete test matrix with `Tested and Passed`, `Tested and Failed`, `Blocked`, and `Not Tested` classifications.

---

## 7. Total Tests Executed
- **Existing Automated Suites (Non-Playwright):** 229 test items across 12 files (plus 5 Playwright files blocked at collection).
- **Custom Dynamic SQA Probe (`sqa_probe.py`):** 24 endpoint/auth/DB checks executed.

---

## 8. Passed Tests
- **Pytest Non-Playwright Suites:** **219 / 229 Passed** (when running `test_audit_and_hardening.py`, `test_care_anywhere.py`, `test_care_security.py`, `test_care_system.py`, `test_chatbot.py`, `test_chronic_care.py`, `test_clinical_safety_matrix.py`, `test_desktop_audit_report_generator.py`, `test_full_system.py` excluding 2 MediaPipe crashes, `test_mcp_protocol.py`, and `test_security_headers_middleware.py`).
- **Custom `sqa_probe.py`:** **20 / 24 Passed** (the 4 mismatches were probe expectation differences on `/api/auth/me` returning `200 {authenticated: false}` by design, `/api/model/status` route path, and duplicate register returning `400` instead of `409`).

---

## 9. Failed Tests
- **`test_audit_and_hardening.py::test_database_sha256_invariant_strict`:** `data/transify.db` SHA-256 (`d31f9f4dc836a690492a7c933e0ead3181b25b8549af3631073291cba02c87a0`) differs from baseline (`9e5ec945a0450f87705c3702790da675777f7eef3d64e1dfe64221c99e097cac`).
- **`test_security_headers_middleware.py::test_conditional_hsts_behavior`:** App emits `max-age=31536000; includeSubDomains; preload` (stronger HSTS) while test expects exact `max-age=31536000`.
- **`test_desktop_audit_report_generator.py` (6 tests):** Failed with `ModuleNotFoundError: No module named 'playwright'`.

---

## 10. Blocked / Skipped Tests
- **5 Playwright Browser Suites (Blocked):** `test_care_browser.py`, `test_csp_browser_regression.py`, `test_fullscreen_and_mobile_header.py`, `test_prelaunch_production_readiness.py`, `test_zero_auto_audio_regression.py` (`playwright` not installed).
- **2 MediaPipe Tests in `test_full_system.py` (Blocked on Windows Python 3.14.6):** `test_live_sign_processor_dual_modes` and `test_live_frame_processor_idle` crash with `Windows fatal exception: code 0xc0000008` inside `mediapipe_c_utils.dispatch_and_free` during `HandLandmarker.detect()`.

---

## 11. Bugs Identified
7 bugs/issues documented in [BUG-REPORT.md](./BUG-REPORT.md) (`BUG-001` through `BUG-007`), covering Windows `/tmp` test isolation, MediaPipe `HandLandmarker` multi-instance/threadpool crash, `requirements.txt` missing `playwright`, HSTS test assertion mismatch, `data/transify.db` SHA-256 drift, duplicate registration returning `400` instead of `409`, and FastAPI `@app.on_event("startup")` deprecation.

---

## 12. Bugs Fixed
- **`BUG-002` Fixed:** Updated `tests/conftest.py` to use `tempfile.gettempdir()` instead of hardcoded `/tmp/isolated_test_transify.db`, unblocking all Windows `pytest` runs.
- **`BUG-001` Partially Mitigated:** Updated `HandTracker` in `src/sign/signframe_pipeline.py` to cache `_shared_landmarkers` per resolved model path, eliminating repeated `HandLandmarker.create_from_options` native allocations. (Note: `HandLandmarker.detect()` still hits native `0xc0000008` in multi-threaded pytest on Python 3.14.6 Windows.)
- **Earlier Session UI/UX Fixes Verified:** Fixed floating WhatsApp/Email overlap on non-Home routes (`index.html`, `app.js`), fixed clipped `Transify 2.0` header logo (`styles.css`, `index.html`), and upgraded floating AI Chat bot icon (`index.html`, `styles.css`).

---

## 13. Remaining Issues
- MediaPipe Tasks C++ `0xc0000008` crash in `HandLandmarker.detect()` on Windows Python 3.14.6 when invoked in multi-threaded pytest (`test_live_sign_processor_dual_modes`, `test_live_frame_processor_idle`).
- `playwright` not installed; 5 browser E2E suites + 6 generator negative tests remain blocked.
- `data/transify.db` SHA-256 checksum drift (`BUG-005`).
- `test_conditional_hsts_behavior` assertion vs `includeSubDomains; preload` (`BUG-004`).

---

## 14. Security Audit Findings
See [SECURITY-AUDIT.md](./SECURITY-AUDIT.md). Overall security posture is **Strong**: Argon2id password hashing, IDOR isolation, RBAC fail-closed registration, CSRF header checks, append-only audit logs with hash chaining, and zero hardcoded secrets or SQLi sinks.

---

## 15. Performance Findings
- **Cold App Import / Startup Time:** `9,385.55 ms` (~9.4s) due to synchronous loading of MediaPipe, scikit-learn models, and SQLite initialization at import time.
- **API Endpoint Response Times:** `3.89 ms` – `59.23 ms` across all tested REST and MCP endpoints (well within sub-100ms targets).

---

## 16. Code Quality Findings
- `src/api/server.py:237` uses deprecated `@app.on_event("startup")` instead of FastAPI `lifespan` context manager.
- `StarletteDeprecationWarning` emitted for `httpx` vs `httpx2` in `TestClient`.
- `tests/conftest.py` uses a fixed filename in temp dir (`isolated_test_transify.db`), which can collide if two `pytest` processes run concurrently.

---

## 17. Regression Testing Results
After applying fixes to `tests/conftest.py` and `src/sign/signframe_pipeline.py`:
- `test_full_system.py` (excluding the 2 Windows Python 3.14 MediaPipe `detect()` crashes): **36 passed**
- `test_mcp_protocol.py`: **6 passed**
- `test_care_anywhere.py` (21), `test_care_security.py` (30), `test_care_system.py` (18), `test_chatbot.py` (8), `test_chronic_care.py` (23), `test_clinical_safety_matrix.py` (28): **128 passed**

---

## 18. Overall Software Quality Assessment
**Assessment: Good / Conditionally Production-Ready (with Environment Pinning).**  
Core clinical safety, authentication, RBAC, MCP protocol, Braille OBR, and chatbot modules are well-tested and verified passing. Production deployment should use **Python 3.11 or 3.12** (as specified in `README.md`) to avoid the Windows/Python 3.14 MediaPipe native threadpool issue, and CI should install `playwright` to run the 5 blocked browser E2E suites.

---

## 19. Recommendations
1. Pin runtime and CI environments to **Python 3.11 or 3.12**.
2. Add `pytest`, `httpx`, and `playwright` to `requirements-dev.txt` and run the 5 blocked browser suites in CI.
3. Update `test_conditional_hsts_behavior` to accept `includeSubDomains; preload` (do not weaken production HSTS).
4. Migrate `@app.on_event("startup")` in `src/api/server.py` to FastAPI `lifespan`.
5. Refresh or document the `data/transify.db` baseline SHA-256 checksum if schema/seed updates are intentional.
