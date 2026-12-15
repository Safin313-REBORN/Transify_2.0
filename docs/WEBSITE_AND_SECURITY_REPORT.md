# Transify 2.0 — Comprehensive Website, Architecture & Security Report

**Report Date:** 2026-12-15  
**Repository:** [Safin313-REBORN/Transify_2.0](https://github.com/Safin313-REBORN/Transify_2.0)  
**Live Deployment:** [https://transify20-production.up.railway.app](https://transify20-production.up.railway.app)  
**API Documentation (Swagger/OpenAPI):** [https://transify20-production.up.railway.app/docs](https://transify20-production.up.railway.app/docs)  
**Official Final Film:** [TRANSIFY_2_0_FINAL_FILM.mp4](../pitch-production/TRANSIFY_2_0_FINAL_FILM.mp4) (`1920×1080`, `24 fps`, `H.264/AAC`, `2m 49s`)

---

## 1. Executive Summary

**Transify 2.0** is an offline-first, multi-modal assistive communication and clinical decision-support web platform built with **FastAPI (ASGI)** and **Vanilla ES6+ JavaScript / HTML5 / CSS3**. It is designed for Deaf, hard-of-hearing, blind, visually impaired, non-verbal, and chronic-care users, with a strict **Zero Auto-Audio privacy invariant** and **WCAG 2.1 AAA** high-contrast accessibility support.

### Live Production Verification (2026-12-15)
| Check | Endpoint / Target | Observed Result |
|---|---|---|
| **Web Application Root** | `GET /` | `200 OK` |
| **Interactive API Docs** | `GET /docs` | `200 OK` |
| **Health Endpoint** | `GET /api/health` | `200 OK` — `status: "healthy"`, Python `3.11.18` |
| **Subsystems Reported Ready** | `/api/health` | `sign_language: ready`, `braille_ocr: ready`, `database: connected`, `tts: ready` |
| **Hosting Platform** | Railway (`sfo` region) | `Transify_2.0` (`● Online`, persistent `/app/data` volume) |

---

## 2. Website & Application Module Breakdown

The single-page application (`src/frontend/index.html`, `src/frontend/static/app.js`, `styles.css`, `motion.js`) and FastAPI backend expose **102 total routes** across three router modules:
- `src/api/server.py` (**68 routes**): Core platform, Auth, Sign, Braille, TTS, MCP, History, Preferences, SPA pages, and SEO/Legal endpoints.
- `src/api/care_routes.py` (**30 routes**): `/api/care/*` clinical triage, ChronicCare, medical vision/audio intake, outbreak alerts, and Zipline logistics.
- `src/api/chatbot_routes.py` (**4 routes**): `/api/chatbot/*` offline-first assistive AI chatbot.

### 2.1 Frontend Pages & SPA Routes
| Route | Module / Purpose |
|---|---|
| `/`, `/dashboard` | Unified Home Dashboard with quick-access Bento cards, Say-Aloud bar, and Transify Care banner |
| `/sign` | Live Sign Translator (ASL & BdSL toggle, 24+ gesture classes, A–Z fingerspelling, sentence builder, 98% Decision Gateway) |
| `/braille` | Optical Braille Recognition (OBR) scanner, Image Quality Assessment (IQA), 6-dot tactile matrix, UEB Grade 1 generator |
| `/voice`, `/stt` | Real-time Speech-to-Text live captions & Text-to-Speech synthesis (`en-US`, `bn-BD`) |
| `/phrases` | Quick accessible communication phrases & history playback |
| `/chat` | Offline-first Multimodal AI Chatbot with training/reset controls |
| `/care`, `/care-intake`, `/clinician` | Transify Care WHO/Merck symptom triage intake & Clinician Review Portal |
| `/chronic`, `/care-chronic` | ChronicCare remote monitoring, wearable telemetry, insulin bolus safety calculator, polypharmacy check |
| `/settings`, `/login` | Theme/High-Contrast mode, Reduced Motion, Language toggle, Argon2id Auth & GDPR account deletion |
| `/privacy`, `/terms`, `/cookies`, `/refund`, `/legal` | Legal & compliance pages |
| `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/sw.js` | SEO, AI crawler manifest, and PWA service worker |

### 2.2 AI, ML & Clinical Subsystems
1. **Hand Sign Recognition (`src/sign/`):**
   - Uses Google MediaPipe `HandLandmarker` (`assets/hand_landmarker.task`) + Scikit-learn classifiers (`models/sign/hagrid_gesture_classifier.joblib`).
   - Enforces Camera Target Box (ROI) containment and 3-frame rolling consensus.
   - **98% Decision Gateway:** Predictions $\ge 0.98$ resolve locally in $< 15\text{ ms}$; ambiguous predictions $< 0.98$ route to the MCP disambiguation resolver (`/api/mcp/sign-resolve`).
2. **Optical Braille Recognition (`src/braille/`):**
   - CLAHE preprocessing + Image Quality Assessment (`/api/braille/iqa`) + ExtraTrees 6-dot classifier.
   - Strict ICEB 2024 UEB Grade 1 compliance with `.txt` / `.brf` export.
3. **Transify Care & ChronicCare (`src/care/`):**
   - WHO Interagency Integrated Triage (RED > YELLOW > GREEN) and Merck Manuals clinical guidelines.
   - Bangladesh emergency escalations (`999`, `16263`) and Zipline medical drone dispatch simulation (`/api/care/logistics/dispatch`).
   - ChronicCare insulin bolus calculator with ability-to-swallow checks, hypoglycemia lockouts, and non-negative correction bounds.
4. **Model Context Protocol (`src/api/server.py`):**
   - JSON-RPC 2.0 endpoints at `/api/mcp` and `/mcp` (`initialize`, `tools/list`, `tools/call`, `ping`) plus `/api/mcp/tools`.

---

## 3. Security Checkup & Live Header Audit

### 3.1 Live Production HTTP Security Headers (`https://transify20-production.up.railway.app/`)
Inspected directly via `curl -sI -X GET https://transify20-production.up.railway.app/` on 2026-12-15:

| Header | Observed Live Value | Status |
|---|---|---|
| `Content-Security-Policy` | `default-src 'self'; script-src 'self' https://www.googletagmanager.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob: https://www.google-analytics.com https://www.googletagmanager.com; media-src 'self' blob: data:; connect-src 'self' https://transify20-production.up.railway.app https://www.google-analytics.com https://analytics.google.com https://www.googletagmanager.com; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests;` | **Pass (Strict zero inline scripts)** |
| `X-Frame-Options` | `DENY` | **Pass (Clickjacking blocked)** |
| `X-Content-Type-Options` | `nosniff` | **Pass (MIME sniffing blocked)** |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | **Pass** |
| `Permissions-Policy` | `camera=(self), microphone=(self), geolocation=()` | **Pass (Least privilege)** |
| `Strict-Transport-Security` | *Not emitted on live Railway response* | **Advisory (See §3.3)** |

### 3.2 Application Security Controls
Grounded in `src/api/server.py` and `QA-REPORT/SECURITY-AUDIT.md`:
- **Authentication & Password Storage:** Argon2id (`argon2-cffi`) with per-user cryptographic salts, `HttpOnly` + `SameSite=Lax` session cookies, bearer token revocation, and SQLite-backed login rate limiting (`login_rate_limits`).
- **CSRF & CORS Protection:** Custom `X-Transify-CSRF` header enforcement; `validate_production_configuration()` fails closed if `CORS_ORIGINS` is wildcard `*` or contains `localhost` in production.
- **DDoS / API Rate Limiting:** Middleware in `src/api/server.py` tracks per-IP request timestamps on `/api/*` (exempting `/api/health`, `/api/models/status`, `/api/telemetry`) and returns HTTP `429`.
- **RBAC & IDOR Prevention:** Normal user registration cannot self-assign `clinician`, `admin`, or `dev_clinician` roles; cross-patient intake access is blocked (`test_care_security.py`: 30/30 passed).
- **Injection & Path Traversal:** Parameterized SQLite queries across `src/database/db.py` and `src/care/db_care.py`; stored XSS payloads sanitized; sample file endpoints block directory traversal (`..`, absolute paths).
- **Tamper-Evident Audit Logging:** `care_audit_logs` enforces append-only triggers with SHA-256 hash chaining (`prev_hash` / `entry_hash`).
- **Privacy & GDPR:** `DELETE /api/auth/delete-account` implements permanent account deletion (GDPR Article 17).
- **Static Source Scan:** Zero `exec()`, zero `shell=True`, zero hardcoded API keys (`sk-`, `AIza`) in `src/**/*.py`.

### 3.3 Security Checkup Findings & Recommendations
1. **HSTS behind Railway Proxy (`Advisory`):** `src/api/server.py` only emits `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload` when `is_direct_https` OR `is_production() and is_trusted_proxy_host(client_host) and x-forwarded-proto == "https"`. On Railway's edge proxy (`railway-hikari`), `Strict-Transport-Security` was not present in the live response, indicating either `ENVIRONMENT` or `is_trusted_proxy_host()` does not match Railway's internal proxy IP. **Recommendation:** Verify `ENVIRONMENT=production` and include Railway's internal proxy CIDR/forwarded-proto handling if HSTS header emission at the app layer is desired.
2. **Playwright E2E Coverage (`Advisory`):** As noted in `QA-REPORT/TEST-SUMMARY.md`, 5 browser E2E test files require `playwright` (listed in `requirements-dev.txt`, omitted from runtime `requirements.txt` to keep the production container lean). **Recommendation:** Run full Playwright + `pytest` suites in CI on Python 3.11/3.12 before major releases.
3. **Optional External LLM Keys:** `.env` is intentionally absent from version control; set `GEMINI_API_KEY` or `OPENAI_API_KEY` in Railway environment variables only if cloud LLM fallback is desired alongside the offline-first models.

---

## 4. QA & Automated Test Summary

From [QA-REPORT/TEST-SUMMARY.md](../QA-REPORT/TEST-SUMMARY.md) and [QA-REPORT/SECURITY-AUDIT.md](../QA-REPORT/SECURITY-AUDIT.md):
- **Backend / API / Clinical / Security Suites:** **219 / 229 passed** across 12 test files (`test_care_security.py` 30/30, `test_security_headers_middleware.py` 24/25, plus clinical safety, chronic care, chatbot, MCP protocol, and Braille OCR suites).
- **SQLite Database Integrity:** `PRAGMA integrity_check` = `ok`, 0 foreign-key violations across 11 tables.
- **API Latency Range:** `3.89 ms` – `59.23 ms`.

### Related Reports in Repository
- [Security Audit Report](../QA-REPORT/SECURITY-AUDIT.md)
- [Software Quality Assurance (SQA) Report](../QA-REPORT/SQA-REPORT.md)
- [Executive Test Summary](../QA-REPORT/TEST-SUMMARY.md)
- [Test Cases Matrix](../QA-REPORT/TEST-CASES.md)
- [Bug Report](../QA-REPORT/BUG-REPORT.md)
- [Complete Technical Audit](../TRANSIFY_2_0_COMPLETE_TECHNICAL_AUDIT.md)
