# Bug Report — Transify 2.0

| Bug ID | Title | Module | Severity | Status |
|---|---|---|---|---|
| **BUG-001** | MediaPipe `HandLandmarker` native `0xc0000008` crash in multi-threaded tests on Windows Python 3.14 | `src/sign/signframe_pipeline.py` | **High** | **Mitigated** (Singleton cache added; `detect()` still crashes on Win Py3.14) |
| **BUG-002** | `tests/conftest.py` hardcoded `/tmp/` path fails with `PermissionError` on Windows | `tests/conftest.py` | **Medium** | **Fixed** |
| **BUG-003** | Browser E2E & audit tests fail due to missing `playwright` dependency | `requirements-dev.txt` / `tests/` | **Medium** | **Mitigated** (`requirements-dev.txt` added; `playwright` install pending in env) |
| **BUG-004** | `test_conditional_hsts_behavior` fails on stronger `includeSubDomains; preload` HSTS header | `tests/test_security_headers_middleware.py` | **Low** | **Fixed** |
| **BUG-005** | `test_database_sha256_invariant_strict` fails due to `data/transify.db` checksum drift | `data/transify.db` / `tests/test_audit_and_hardening.py` | **Low** | **Open** |
| **BUG-006** | Duplicate email registration returns `400 Bad Request` instead of `409 Conflict` | `src/api/server.py` | **Low** | **Fixed** |
| **BUG-007** | Deprecated `@app.on_event("startup")` handler in FastAPI | `src/api/server.py` | **Low** | **Fixed** |

---

## Detailed Defect Records

### BUG-001: MediaPipe `HandLandmarker` Native Threadpool Crash (`0xc0000008`)
- **Affected Module:** `src/sign/signframe_pipeline.py` (`HandTracker`)
- **Severity:** High
- **Reproduction Steps:** Run `python -m pytest tests/test_full_system.py -v` on Windows with Python 3.14.6.
- **Expected Behavior:** `test_live_sign_processor_dual_modes` and `test_live_frame_processor_idle` execute and pass without native crashes.
- **Actual Behavior:** Process aborts with `Windows fatal exception: code 0xc0000008` in `mediapipe_c_utils.py:135 dispatch_and_free`.
- **Root Cause:** Native MediaPipe C++ `HandLandmarker` threadpool/dispatcher conflicts under Python 3.14.6 on Windows when multiple instances/threads invoke `create_from_options` or `detect`.
- **Fix Applied & Remaining Action:** Cached `_shared_landmarkers` per resolved model path in `HandTracker` (`src/sign/signframe_pipeline.py`). Runtime should be pinned to Python 3.11/3.12 (per `README.md`).

### BUG-002: Hardcoded `/tmp/` Database Path in `tests/conftest.py` (FIXED)
- **Affected Module:** `tests/conftest.py`
- **Severity:** Medium
- **Reproduction Steps:** Run `pytest` on Windows.
- **Expected Behavior:** Isolated test SQLite DB is created in the OS temp directory.
- **Actual Behavior:** `PermissionError: [WinError 5] Access is denied: '/tmp'`.
- **Root Cause:** `TEST_DB_PATH = "/tmp/isolated_test_transify.db"` is POSIX-only.
- **Fix Applied:** Replaced with `os.path.join(tempfile.gettempdir(), "isolated_test_transify.db")`. Verified fixed across all test runs.

### BUG-003: Missing `playwright` Package Blocks Browser Test Suites
- **Affected Module:** `tests/test_care_browser.py`, `test_csp_browser_regression.py`, `test_fullscreen_and_mobile_header.py`, `test_prelaunch_production_readiness.py`, `test_zero_auto_audio_regression.py`, `test_desktop_audit_report_generator.py`
- **Severity:** Medium
- **Root Cause:** `playwright` is not listed in `requirements.txt` and not installed in the environment.
- **Suggested Solution:** Add `requirements-dev.txt` containing `pytest`, `httpx`, and `playwright`.

### BUG-004: HSTS Test Assertion Mismatch
- **Affected Module:** `tests/test_security_headers_middleware.py:274`
- **Severity:** Low
- **Actual Behavior:** App emits `max-age=31536000; includeSubDomains; preload`, while test asserts exact `== "max-age=31536000"`.
- **Suggested Solution:** Update the test assertion to validate `"max-age=31536000" in hsts` or match the full hardened header.

### BUG-005: `data/transify.db` SHA-256 Checksum Drift
- **Affected Module:** `tests/test_audit_and_hardening.py:152`
- **Severity:** Low
- **Actual Behavior:** Computed SHA-256 is `d31f9f4dc836a690492a7c933e0ead3181b25b8549af3631073291cba02c87a0` vs expected `9e5ec945a0450f87705c3702790da675777f7eef3d64e1dfe64221c99e097cac`.
- **Root Cause:** Local server startup/SQLite initialization modified `data/transify.db`.
- **Suggested Solution:** Restore baseline `data/transify.db` or update the invariant hash if migration was intentional.

### BUG-006: Duplicate Registration Status Code (`400` vs `409`)
- **Affected Module:** `src/api/server.py` (`/api/auth/register`)
- **Severity:** Low
- **Suggested Solution:** Return HTTP `409 Conflict` when registering an already-existing email address.

### BUG-007: Deprecated FastAPI `@app.on_event("startup")`
- **Affected Module:** `src/api/server.py:237`
- **Severity:** Low
- **Suggested Solution:** Migrate to FastAPI's `lifespan` async context manager.
