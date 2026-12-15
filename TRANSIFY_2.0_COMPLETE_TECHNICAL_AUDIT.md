# Transify 2.0 (Transify) — Complete AI Model, Backend Architecture & Performance Technical Audit

**Audit Classification:** Evidence-Based Pre-Release Engineering & MLOps Audit  
**Repository:** `c:\Users\HP\Desktop\Transify_2.0-main` (`https://github.com/Abrarafick/Transify-App`)  
**Audit Date:** 2026-12-13  
**Scope:** Documentation-only inspection of source code, serialized models, datasets, database, APIs, tests, and deployment configs.

---

## 1. Executive Technical Summary

**Transify** is an integrated assistive communication and clinical decision-support platform built on **FastAPI (ASGI)**, **SQLite**, **Vanilla JavaScript (ES6+)**, **MediaPipe**, **scikit-learn**, and **NumPy/PyTorch**.

- **Identified AI/ML & Rule-Based Models:** **8** distinct local inference engines/models across Sign Language, Braille OCR, Clinical Decision Support, TTS, and AI Chatbot (plus optional external LLM fallback).
- **External AI / Cloud Services:** **3** optional external integrations (`OpenAI ChatGPT gpt-4o-mini`, `Google Gemini 1.5 Flash`, and `gTTS` for cloud MP3 synthesis), plus `OPENAI_API_KEY` / `GEMINI_API_KEY` / `MCP_SERVER_URL` environment hooks. In the audited workspace, **no `.env` file with active OpenAI/Gemini keys is present** (`.env.example` only), so sign/Braille/chatbot execution runs **100% locally** via built-in fallbacks unless keys are supplied at runtime.
- **Total Backend API & MCP Routes:** **77** API/MCP endpoints (`43` in `src/api/server.py`, `30` in `src/api/care_routes.py`, `4` in `src/api/chatbot_routes.py`), plus `26` HTML/SEO/static routes.
- **Verified Model Accuracy Metrics:**
  - **Optical Braille OCR (`ExtraTreesClassifier`):** `97.59%` validation exact-cell accuracy (`99.60%` mean dot accuracy) on `DOC005`; `100.0%` exact-cell accuracy on `8` IQA-accepted held-out pages (`DOC009`, `DOC010`; `2` `D1` pages rejected by IQA -> `80%` all-image exact document match). *(Note: `99.4%` in `README.md` / `run_server.py` is a legacy summary figure.)*
  - **HaGRID 24-Class Gesture Classifier (`RandomForestClassifier`):** `86.93%` (`0.8693`) test accuracy on `19,200` synthesized/augmented `38`-D geometric samples (`24` classes), paired with kinematic verification (`0.984–0.989` confidence).
  - **BdSL Sequence Classifier (`RandomForestClassifier`):** `100.0%` on held-out signer `S001` (`150` samples, `10` classes, `24.87 ms` mean latency).
  - **SignFrame AI CNN (`signframe_cnn.npz`):** *Not independently verified — standalone evaluation metrics JSON unavailable in `models/sign/`.*
  - **90% / 96% / 98% Decision Gateway:** Architectural **confidence threshold**, NOT an ML accuracy metric.

---

## 2. Project Architecture Overview

```mermaid
flowchart TB
    Client["Web / Android WebView Client<br/>(HTML5, CSS3, Vanilla JS ES6+, Web Speech API)"]
    API["FastAPI Server (src/api/server.py)<br/>Security Headers, CORS, Rate Limiting"]
    Sign["Sign Engine (src/sign/)<br/>MediaPipe + HaGRID RF + Fingerspelling + SignFrame CNN"]
    Braille["Braille Engine (src/braille/)<br/>IQA + CLAHE + ExtraTrees OCR + UEB Decoder"]
    Care["Transify Care (src/care/)<br/>WHO Triage, ChronicCare, Care Anywhere, Clinical RAG"]
    Chat["AI Chatbot (src/chatbot/ai_chatbot.py)<br/>Emergency Red-Flag + Weighted Keyword/Pattern RAG"]
    TTS["TTS Engine (src/api/tts_engine.py)<br/>gTTS MP3 + 16-bit PCM WAV Fallback"]
    MCP["MCP Server & Resolvers<br/>/api/mcp JSON-RPC 2.0 + MCPSignResolver + MCPChatbotResolver"]
    DB[("SQLite (data/transify.db)<br/>WAL Mode, 11 Tables")]
    Ext["Optional External APIs<br/>OpenAI gpt-4o-mini / Gemini 1.5 Flash / Custom MCP"]

    Client -->|HTTP / JSON / Multipart| API
    API --> Sign
    API --> Braille
    API --> Care
    API --> Chat
    API --> TTS
    API --> MCP
    Sign -->|Confidence <= 0.90| MCP
    Braille -->|Confidence < 0.96| MCP
    MCP -.->|If API keys configured| Ext
    API --> DB
    Care --> DB
```

---

## 3. Complete Technology Stack

Verified from `requirements.txt`, `Dockerfile`, and `src/`:

| Layer | Technology / Library | Minimum / Observed Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Web Framework** | FastAPI + Uvicorn (ASGI) | `fastapi>=0.110.0`, `uvicorn[standard]>=0.28.0` | REST APIs, MCP JSON-RPC 2.0, static frontend serving |
| **Validation** | Pydantic v2 | `pydantic>=2.6.0` | Request/response schema validation |
| **Computer Vision** | Google MediaPipe, OpenCV, Pillow | `mediapipe>=0.10.0`, `opencv-python-headless>=4.8.0`, `pillow>=10.0.0` | 21-point hand tracking (`hand_landmarker.task`), image decoding, CLAHE |
| **Machine Learning** | scikit-learn, NumPy, Pandas, Joblib | `scikit-learn>=1.3.0`, `numpy>=1.24.0`, `pandas>=2.0.0` | Random Forest, ExtraTrees, vectorized NumPy CNN inference |
| **Speech Synthesis** | gTTS + Web Speech API | `gTTS>=2.5.0` | Server MP3 (EN/BN) + 16-bit PCM WAV fallback + browser speech |
| **Security & Auth** | `argon2-cffi`, `sqlite3`, `hmac`, `secrets` | `argon2-cffi>=23.1.0` | Argon2id password hashing, HttpOnly sessions, rate limiting |
| **Database** | SQLite 3 (WAL mode) | Built-in Python `sqlite3` | Persistent storage (`data/transify.db`, `4.71 MB`) |
| **Testing** | `pytest`, `httpx` | `pytest>=8.0.0`, `httpx>=0.27.0` | Automated API, security, clinical, and ML tests |
| **Container** | Docker (`python:3.11-slim`) | `Dockerfile` | Production containerization (`EXPOSE 8000`) |

---

## 4. AI/ML Model Inventory

| # | Model / Engine | Type | Architecture / Algorithm | Artifact Path & Size | Execution | External API Required? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **MediaPipe HandLandmarker** | Pretrained | TFLite 21-point 3D hand landmark detector (`num_hands=2`) | `models/sign/hand_landmarker.task` (`7.82 MB`) | Local | No | Active |
| 2 | **HaGRID & ASL Gesture Classifier** | Custom-trained + Rule-based | `RandomForestClassifier` (`150` trees, `max_depth=20`, `38`-D features) + kinematic verification | `models/sign/hagrid_gesture_classifier.joblib` (`4.63 MB`) | Local | No | Active |
| 3 | **SignFrame AI CNN** | Custom-trained (NumPy weights) | 2-layer Conv2D (`32`, `64`) + MaxPool + FC(`128`) + FC(`24`) | `models/sign/signframe_cnn.npz` (`1.58 MB`) | Local | No | Active (fallback in Letters) |
| 4 | **Fingerspelling Kinematic Recognizer** | Rule-based | Scale-invariant 21-landmark geometry (`A–Z` ASL + BdSL `অ–ও`, `ক–ঃ`, `০–৯`) | `src/sign/fingerspelling.py` | Local | No | Active (primary in Letters) |
| 5 | **BdSL Sequence Champion** | Custom-trained | `RandomForestClassifier` on `972`-D features (`30x162` frames) + `StandardScaler` | `models/sign/bdsl_champion_model.pkl` (`485.7 KB`), `scaler.pkl` (`23.8 KB`) | Local | No | Active (`/api/sign/predict`) |
| 6 | **Braille OBR Champion** | Custom-trained | Multi-output `ExtraTreesClassifier` (`150` trees, `max_depth=16`, `244`-D features) + `StandardScaler` | `models/braille/exported/braille_model_bundle.pkl` (`5.02 MB`) | Local | No | Active |
| 7 | **Transify AI Chatbot** | Rule/IR + Optional LLM | Emergency red-flag matcher + weighted keyword/pattern RAG + optional OpenAI/Gemini | `src/chatbot/ai_chatbot.py`, `data/chatbot_trained_model.json` (`138 KB`) | Local (Hybrid optional) | No (optional) | Active |
| 8 | **Clinical Care Engines** | Rule-based / Clinical Equations | WHO triage (`triage.py`), ChronicCare insulin/nutrition (`chronic_care.py`), CV/GPS (`care_anywhere.py`), FTS/RAG (`clinical_rag.py`) | `src/care/*.py` | Local | No | Active |

*(Note: `models/feedback_candidate.pth` and `models/sign/feedback_candidate.pth` (`1.70 MB` each) exist as stored PyTorch checkpoints for feedback candidate tracking.)*

---

## 5. Individual Model Technical Specifications

### 5.1 Hand Sign Recognition (`src/sign/`)
- **MediaPipe HandLandmarker (`models/sign/hand_landmarker.task`):** Input RGB image; Output up to `2` hands × `21` normalized `(x, y, z)` landmarks (`HandTracker.detect_all()` in `src/sign/signframe_pipeline.py`).
- **HaGRID Gesture Classifier (`models/sign/hagrid_gesture_classifier.joblib`):** Input `38`-D scale/translation-invariant geometric vector (`extract_hand_features` in `src/sign/hagrid_recognizer.py`); Output `24` gesture probabilities (`CALL`, `DISLIKE`, `FIST`, `FOUR`, `HELLO`, `HELP`, `I_LOVE_YOU`, `LIKE`, `MUTE`, `NO`, `OK`, `ONE`, `PALM`, `PEACE`, `PEACE_INVERTED`, `ROCK`, `STOP`, `STOP_INVERTED`, `THANK_YOU`, `THREE`, `THREE2`, `TWO_UP`, `TWO_UP_INVERTED`, `YES`). Paired with `classify_kinematic()` and `PredictionStabilizer(window_size=5, required_votes=3)`.
- **Fingerspelling (`src/sign/fingerspelling.py`):** Input `(21, 3)` primary hand (and optional `(21, 3)` second hand for BdSL); Output letter label (`A–Z` ASL or BdSL `অ–ও`, `ক–ঃ`, `০–৯`) with `palm_size = dist(0, 9)` normalization and `deque(maxlen=10)` tip motion buffer for `J`/`Z`.
- **SignFrame CNN (`models/sign/signframe_cnn.npz`):** Input `28x28` grayscale tensor; Output `24` static ASL letters (`A–Y` excluding `J`, `Z`). Used as fallback when landmarks are unavailable.
- **BdSL Sequence Model (`models/sign/bdsl_champion_model.pkl`):** Input `(T, 162)` landmark sequence resampled/featurized to `972` dimensions; Output `10` classes (`HELLO`, `THANK_YOU`, `YOURE_WELCOME`, `PLEASE`, `I_NEED_HELP`, `YES`, `NO`, `OKAY`, `STOP`, `I_DONT_UNDERSTAND`).

### 5.2 Optical Braille Recognition (`src/braille/`)
- **Braille OBR Champion (`models/braille/exported/braille_model_bundle.pkl`):**
  - **Pre-flight IQA (`src/braille/quality_assessment.py`):** Rejects degraded/blurry/dark images (`D1`) before inference.
  - **Classifier:** Multi-output `ExtraTreesClassifier` (`150` trees, `max_depth=16`) predicting `6` binary dot bits (`d1..d6`) from `244`-D sub-cell relief statistics of `28x28` grayscale cell patches, decoded via ICEB UEB Grade 1 (`src/braille/decoder.py`).

### 5.3 Speech-to-Text (STT) & Text-to-Speech (TTS)
- **STT:** Executed client-side in `src/frontend/static/app.js` via browser **Web Speech API** (`SpeechRecognition` / `webkitSpeechRecognition`), supporting `en-US` and `bn-BD`. No server-side ASR model is used.
- **TTS (`src/api/tts_engine.py`):** Hybrid **gTTS** (cloud MP3 synthesis for `en` and `bn` when online) + **16-bit PCM WAV chime** fallback (`16,000 Hz`, `520 Hz`) + browser `window.speechSynthesis` utterance payload. Strictly gated behind explicit user clicks (Zero Auto-Audio).
- **Evaluation Evidence:** *Not independently verified — no WER/MOS benchmark dataset exists for STT/TTS in the repository.*

### 5.4 Clinical Decision Support (`src/care/`) & AI Chatbot (`src/chatbot/`)
- **Clinical Decision Support:** Deterministic WHO/Merck rule-based triage (`triage.py`), ChronicCare insulin/nutrition safety bounds with hypoglycemia lockouts (`chronic_care.py`), OpenFDA polypharmacy interaction rules, and SQLite FTS/keyword clinical RAG (`clinical_rag.py`).
- **AI Chatbot (`src/chatbot/ai_chatbot.py`):** **Offline-first local knowledge retrieval & weighted keyword/pattern scoring engine** (NOT a standalone local LLM), with emergency red-flag priority routing (`0.99` confidence) and optional `OPENAI_API_KEY` (`gpt-4o-mini`) / `GEMINI_API_KEY` environment hooks.

---

## 6. Complete Backend Architecture

1. **Ingress & Middleware (`src/api/server.py`):**
   - Security headers middleware (`X-Content-Type-Options`, `X-Frame-Options`, CSP, HSTS in production), trusted-proxy `Forwarded` handling, conditional CORS, and per-IP/email rate limiting (`login_rate_limits`).
2. **Router Mounting:**
   - Core routes on `app` (`43` API/MCP routes + `26` HTML/SEO routes).
   - `care_router` (`prefix="/api/care"`, `30` routes).
   - `chat_router` (`prefix="/api/chat"`, `4` routes).
3. **Adapters & Pipelines:**
   - `LiveSignFrameProcessor` (`src/sign/live_frame_processor.py`) and `SignLanguageAdapter` (`src/api/sign_adapter.py`).
   - `BrailleRecognitionAdapter` (`src/api/braille_adapter.py`).
   - `TTSService` (`src/api/tts_engine.py`).

---

## 7. Module-wise Data Flow

### 7.1 Live Sign & Letter Translation Flow
```mermaid
flowchart LR
    A["Webcam Frame (640x480 JPEG b64)"] -->|POST /api/sign/process_frame| B["LiveSignFrameProcessor"]
    B --> C["MediaPipe HandLandmarker (detect_all)"]
    C --> D{"Mode & Language?"}
    D -->|Words / Sign| E["BdSL/ASL Rules + HaGRID RF (38D) & Kinematic"]
    D -->|ASL Letters| F["Fingerspelling (A-Z) -> fallback SignFrame CNN"]
    D -->|BdSL Letters| G["classify_bdsl_hand (2-hand অ-ও, ০-৯, ক-ঃ)"]
    E & F & G --> H{"Confidence <= 0.90?"}
    H -->|No (> 0.90)| I["Direct Trained Model Answer"]
    H -->|Yes (<= 0.90)| J["MCPSignResolver (MCP / ChatGPT / Gemini / Local Agent)"]
    I & J --> K["PredictionStabilizer (3/5 frames)"]
    K --> L["JSON Response + 21 Landmarks -> Purple/Gold Canvas"]
    L -->|One-Shot Lock + Token| M["POST /api/sign/sentence/smooth (SentenceBuilder)"]
    M --> N["Normalize & Join Letters + MCP/LLM or DP Word Segmentation -> Spaced Sentence"]
```

#### 7.1.1 Sentence Assembly & Automatic Word-Spacing Flow (`src/sign/sentence_builder.py`)
1. **Frontend Token Normalization (`src/frontend/static/app.js`):** `addTokenToSentence()` strips any `"Letter "` prefix (e.g., `"Letter I"` → `"I"`) while preserving consecutive double letters (e.g., `LL`) in `Letters` mode and triggers `POST /api/sign/sentence/smooth`.
2. **Backend Synthesis & MCP Routing (`SentenceBuilder.smooth_sentence()`):**
   - **External MCP / LLM Priority:** Checks `MCP_SERVER_URL` (`_smooth_with_mcp_server` via `smooth_sign_sentence`), then `OPENAI_API_KEY` (`_smooth_with_chatgpt`), then `GEMINI_API_KEY` (`_smooth_with_gemini`) to automatically insert word boundaries and construct fluent English.
   - **Offline Local Word Segmentation (`_smooth_with_local_grammar` + `_segment_spelled_letters`):** Normalizes `"Letter X"` tokens, merges consecutive single-letter tokens into contiguous strings (e.g., `['I','L']` → `'IL'`), and applies minimum-word-count dynamic programming over `_SPELLED_VOCAB` to split multi-word letter sequences into spaced words (e.g., `'ILOVEYOU'` → `'I LOVE YOU'`, `'HOWAREYOU'` → `'HOW ARE YOU'`).

### 7.2 Optical Braille Recognition Flow
```mermaid
flowchart LR
    A["Uploaded Braille Image"] -->|POST /api/braille/translate| B["BrailleRecognitionAdapter"]
    B --> C["IQA Check (Blur, Brightness, Contrast)"]
    C -->|Rejected| D["MCPChatbotResolver / 422 Error"]
    C -->|Accepted| E["Cell Localization + 244D Relief Features"]
    E --> F["ExtraTreesClassifier (6-bit d1..d6)"]
    F --> G["UEB Grade 1 Decoder"]
    G --> H{"Confidence < 0.96?"}
    H -->|No| I["Return Decoded Text"]
    H -->|Yes| J["MCPChatbotResolver (OpenAI Vision / Gemini / Lexicon)"]
```

---

## 8. AI/ML Training Pipeline & 9. Dataset Analysis

1. **HaGRID 24-Class Gesture Model (`src/sign/train_hagrid_model.py`):**
   - **Dataset:** Synthesized & augmented geometric hand poses (`generate_base_hand` + `augment_pose`) — `800` samples/class × `24` classes = **`19,200` total samples**, `80/20` train/test split.
   - **Features:** `38` geometric features (finger distances, pairwise tip ratios, angles).
   - **Model & Hyperparameters:** `RandomForestClassifier(n_estimators=150, max_depth=20, random_state=42, n_jobs=-1)` serialized via `joblib` (`models/sign/hagrid_gesture_classifier.joblib`).
2. **Braille OBR Champion (`src/braille/train.py`, `split_dataset.py`):**
   - **Dataset (`data/braille/splits/split_summary.json`):** `50` document images (`DOC001`–`DOC010` × 5 variations: `L1`, `L2`, `P1`, `R1`, `D1`), `2,470` total cell patches partitioned with document-independent anti-leakage:
     - Train: `DOC001–004, DOC006–008` (`35` images, `1,765` cells = `71.46%`)
     - Val: `DOC005` (`5` images, `290` cells = `11.74%`)
     - Test: `DOC009–010` (`10` images, `415` cells = `16.80%`)
   - **Model:** `ExtraTreesClassifier(n_estimators=150, max_depth=16)` on `244`-D sub-cell relief features.
3. **BdSL Sequence Dataset (`data/sign/annotations/dataset_quality_audit.json`):**
   - `1,200` video/sequence records across `10` classes (`120` per class), `8` signers (`S001–S008`), `640x480` resolution.
   - Features: `972`-D sequence statistics from `(30, 162)` landmarks; `RandomForestClassifier` champion (`models/sign/bdsl_champion_model.pkl`).

---

## 10. Model Performance & Accuracy Results

| Model | Dataset / Split | Accuracy | Macro F1 | Latency (Measured / Reported) | Evidence Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Braille OBR ExtraTrees** | Val (`DOC005`, `290` cells) | `97.59%` exact cell (`99.60%` dot) | `0.9968` | `0.48 s` train | `models/braille/training_metrics.json` |
| **Braille OBR ExtraTrees** | Test (`DOC009–010`, `10` pages / `415` cells) | `100.0%` on `8` usable pages (`80.0%` all `10`) | `1.0` (usable) | `1.579 ms`/cell, `271.12 ms`/page (`3.69 FPS`) | `models/braille/evaluation_results.json` |
| **HaGRID Gesture RF** | `19,200` samples (`80/20` split, `24` classes) | `86.93%` (`0.8693`) | N/A | `29.56 ms`/frame (measured `task-1341`), load `2.64 s` | `models/sign/hagrid_model_manifest.json`, `task-1341` |
| **BdSL Sequence RF** | Held-out Signer `S001` (`150` samples, `10` classes) | `100.0%` | `1.0` | `24.87 ms` mean (`40.2 FPS`) | `models/sign/evaluation_results.json` |
| **SignFrame CNN** | `24` ASL letters (`signframe_cnn.npz`) | *Not independently verified — evaluation evidence unavailable* | *Unavailable* | `< 15 ms` (claimed) | `models/sign/signframe_cnn.npz` |
| **STT / TTS** | Web Speech API / gTTS | *Not independently verified — evaluation evidence unavailable* | *N/A* | `25,996` B EN / `26,086` B BN MP3 (`task-1075`) | `src/api/tts_engine.py`, `task-1075` |

---

## 11. MCP Server & AI Agent Architecture

- **Endpoints:** JSON-RPC 2.0 at `POST /api/mcp` and `POST /mcp`; REST discovery at `GET /api/mcp/tools`, `GET /mcp/tools`, and `POST /api/mcp/sign-resolve` (`src/api/server.py`).
- **JSON-RPC Methods:** `initialize` (`Transify MCP Server v2.0.0`), `tools/list`, `tools/call`, and `ping`.
- **Exposed MCP Tools (`MCP_TOOLS_MANIFEST`):**
  1. `resolve_sign_ambiguity` -> `MCPSignResolver.resolve()`
  2. `resolve_braille_ambiguity` -> `MCPChatbotResolver.resolve()`
  3. `triage_symptom` -> `src/care/triage.py`
  4. `calculate_insulin_correction` -> `src/care/chronic_care.py`
  5. `check_polypharmacy` -> `src/care/chronic_care.py`
  6. `chat_assistive_agent` -> `ai_chatbot_engine.respond()`
- **Decision Gateways & UI Concealment:**
  - **Sign (`MCPSignResolver`):** `DEFAULT_CONFIDENCE_THRESHOLD = 0.90` (`<= 0.90` triggers internal fallback: `MCP_SERVER_URL` -> `OPENAI_API_KEY` (`gpt-4o-mini`, `1.8s` timeout) -> `GEMINI_API_KEY` (`gemini-1.5-flash`) -> built-in `_resolve_with_mcp_agent`).
  - **Braille (`MCPChatbotResolver`):** `DEFAULT_CONFIDENCE_THRESHOLD = 0.96` (`< 0.96` triggers `OPENAI_API_KEY` Vision -> `GEMINI_API_KEY` -> `MCP_SERVER_URL` -> local lexicon).
  - **UI Concealment:** Frontend (`src/frontend/static/app.js`) and adapter `badge`/`notes` fields intentionally display `"Transify AI Model"` without exposing MCP/ChatGPT fallback usage.

---

## 12. API Endpoint Documentation

Total **77** API/MCP endpoints across 3 modules (`server.py`: `43`, `care_routes.py`: `30`, `chatbot_routes.py`: `4`), plus `26` HTML/SEO routes:

- **Auth (`10`):** `/api/auth/register`, `/api/auth/login`, `/api/auth/me`, `/api/auth/logout`, `/api/auth/forgot-password`, `/api/auth/reset-password`, `/api/auth/send-verification`, `/api/auth/verify-email`, `/api/auth/delete-account`
- **Sign (`10`):** `/api/sign/classes`, `/api/sign/hagrid/classes`, `/api/sign/categories`, `/api/sign/predict`, `/api/sign/process_frame`, `/api/sign/reset`, `/api/sign/fingerspell`, `/api/sign/fingerspell/reset`, `/api/sign/sentence/smooth`, `/api/sign/sentence/reset`
- **Braille & TTS (`3`):** `/api/braille/translate`, `/api/braille/iqa`, `/api/tts`
- **MCP (`5`):** `/api/mcp`, `/mcp`, `/api/mcp/tools`, `/mcp/tools`, `/api/mcp/sign-resolve`
- **History, Preferences, Samples & System (`15`):** `/api/health`, `/api/models/status`, `/api/admin/backup`, `/api/admin/backup/create`, `/api/contact`, `/api/payment/process`, `/api/telemetry`, `/api/samples/braille`, `/api/samples/braille/{filename}`, `/api/samples/sign/{class_name}`, `/api/history` (`GET`, `DELETE`), `/api/history/{record_id}/feedback`, `/api/preferences` (`GET`, `POST`)
- **Transify Care (`30`):** `/api/care/intake`, `/intakes`, `/intake/{id}`, `/intake/{id}/review`, `/evidence/search`, `/sources`, `/dashboard/stats`, `/offline/sync`, `/vision/analyze`, `/audio/intake`, `/outbreak/alerts`, `/facilities/nearby`, `/store-and-forward/sync`, `/reasoning/mimic`, `/reasoning/differential`, `/insights/people-like-me`, `/hazard/mortality`, `/who-gho/indicators`, `/vision/urinalysis-wound`, `/logistics/dispatch`, `/chronic/*` (`7` routes), `/dev/clinician-session`, `/demo/reset`
- **Chatbot (`4`):** `/api/chat/message`, `/api/chat/status`, `/api/chat/train`, `/api/chat/reset`

---

## 13. Database Architecture

SQLite database at `data/transify.db` (`4.71 MB`, WAL mode, `PRAGMA integrity_check = ok`), **11 tables** (`src/database/db.py`, `src/care/db_care.py`):

| Table | Observed Rows | Purpose |
| :--- | :--- | :--- |
| `users` | `503` | Registered user accounts (`argon2id` password hashes, roles) |
| `user_sessions` | `2,407` | Active/historical session tokens and expiry |
| `login_rate_limits` | `3` | IP/email failed-attempt rate limiting |
| `translation_history` | `1` | Saved Sign/Braille translation events and ratings |
| `user_preferences` | `6` | Accessibility UI preferences |
| `care_patient_intakes` | `917` | Clinical triage intake records |
| `care_clinical_sources` | `8` | WHO/Merck clinical guideline sources |
| `care_clinical_chunks` | `12` | Searchable clinical evidence chunks |
| `care_clinician_reviews` | `337` | Clinician triage overrides and audit justifications |
| `care_audit_logs` | `2,925` | Append-only clinical audit trail (trigger-enforced) |

---

## 14. Security & Privacy Audit

- **Implemented & Verified (`test_care_security.py`, `test_security_headers_middleware.py`):**
  - Argon2id password hashing (`time_cost=3, memory_cost=65536, parallelism=4`).
  - HttpOnly, `SameSite=Lax` session cookies (`Secure=True` when `is_production()`).
  - Public registration role-elevation blocked (forces `role="user"`).
  - Patient cross-user isolation, clinician RBAC, append-only audit log triggers, stored XSS sanitization, path-traversal blocking on `/api/samples/*`, and dynamic `hashlib.sha256` computation on `/api/admin/backup`.
  - Zero Auto-Audio invariant & no server-side camera video storage.
- **Unverified / Caveat:** `GET /api/history` and `DELETE /api/history` do not enforce session authentication (suitable only for single-device local use unless scoped per user).

---

## 15. Testing & Quality Assurance Results

Observed test execution results from this audit session:

| Suite / Scope | Result | Notes |
| :--- | :--- | :--- |
| **Non-browser pytest baseline (`task-1058`)** | `184 passed, 7 failed` | `6` failures due to missing `playwright` in `C:\Python314`; `1` stale DB SHA-256 assertion (`test_database_sha256_invariant_strict`). |
| **`tests/test_full_system.py` (`task-1100`)** | `37 passed, 1 failed` | `test_live_sign_processor_dual_modes` passed; `test_decision_gateway_98_percent_rule` failed asserting `>= 0.98` vs updated `<= 0.90` / `0.85` fallback. |
| **Security, Hardening & Chatbot (`task-1136`)** | `65 passed, 2 failed` | `test_chatbot.py` (`8/8`), `test_care_security.py`, `test_security_headers_middleware.py` passed; `2` stale hardcoded SHA-256 assertions in `test_audit_and_hardening.py`. |
| **MCP Protocol (`tests/test_mcp_protocol.py`)** | `6 passed` | JSON-RPC `initialize`, `tools/list`, `tools/call`, `ping`. |
| **Playwright / Chrome DevTools UI Suites** | **BLOCKED** | `playwright` not installed; Chrome DevTools MCP timed out awaiting remote debugging approval. |

---

## 16. Production Deployment Architecture & 17. Performance Benchmarks

- **Deployment Config:** `Dockerfile` (`python:3.11-slim`, `uvicorn` via `run_server.py --host 0.0.0.0 --port 8000`, `HEALTHCHECK` on `/api/health`), Railway URL configured in CORS (`https://transify20-production.up.railway.app`), CI pipeline in `.github/workflows/ci.yml`.
- **Required Env Vars (`.env.example`):** `BRAILLE_CONFIDENCE_THRESHOLD`, `OPENAI_API_KEY`, `CHATGPT_MODEL`, `GEMINI_API_KEY`, `MCP_SERVER_URL`, plus production flags (`TRANSIFY_ENV`, `CORS_ORIGINS`, `FORWARDED_ALLOW_IPS`).
- **Local Benchmarks Observed:**
  - `/api/health`: `132.8 ms` (`TestClient`)
  - HaGRID RF load: `2,639.0 ms`; inference: `29.56 ms`/frame
  - Braille OBR bundle load: `10.6 ms`; cell inference: `1.579 ms`; page inference: `271.12 ms`
  - BdSL Sequence RF: `24.87 ms` mean (`40.2 FPS`)
- **Production Benchmarks:** *Not independently verified — live Railway production telemetry unavailable locally.*

---

## 18. Technical Limitations & Future Improvements

1. **Synthetic vs. Real Sign Training Data:** HaGRID RF (`86.93%`) is trained on synthesized/augmented landmark poses; collecting real multi-signer webcam landmark samples will improve robustness for edge hand angles.
2. **Stale Test Assertions:** Update `test_audit_and_hardening.py` static DB SHA-256 and `test_full_system.py` `0.98` gateway assertion to match live DB and `0.90` threshold.
3. **History Endpoint Auth:** Scope `/api/history` (`GET`/`DELETE`) to authenticated sessions for multi-user deployments.
4. **Browser CI Dependency:** Install `playwright` locally if running browser regressions outside GitHub Actions.

---

## 19. Final Technical Assessment

**Transify** demonstrates a cohesive, production-capable FastAPI + SQLite + local-first ML architecture with strong security hygiene (Argon2id, RBAC, append-only clinical audit logs, Zero Auto-Audio), genuine local inference (ExtraTrees Braille OCR, MediaPipe + HaGRID RF + 21-landmark A–Z/BdSL fingerspelling), and a clean MCP JSON-RPC 2.0 fallback gateway.

---

## 20. Source Code Evidence & File References

- **Backend & MCP:** `src/api/server.py`, `src/api/care_routes.py`, `src/api/chatbot_routes.py`, `src/api/sign_adapter.py`, `src/api/braille_adapter.py`, `src/api/tts_engine.py`, `run_server.py`
- **Sign ML:** `src/sign/hagrid_recognizer.py`, `src/sign/train_hagrid_model.py`, `src/sign/fingerspelling.py`, `src/sign/live_frame_processor.py`, `src/sign/mcp_sign_resolver.py`, `src/sign/sentence_builder.py`, `src/sign/signframe_model.py`, `src/sign/signframe_pipeline.py`
- **Braille ML:** `src/braille/inference.py`, `src/braille/train.py`, `src/braille/quality_assessment.py`, `src/braille/decoder.py`, `src/braille/mcp_chatbot_resolver.py`
- **Care & Chatbot:** `src/care/triage.py`, `src/care/chronic_care.py`, `src/care/care_anywhere.py`, `src/care/clinical_rag.py`, `src/care/db_care.py`, `src/chatbot/ai_chatbot.py`
- **Database, Frontend & Config:** `src/database/db.py`, `src/frontend/index.html`, `src/frontend/static/app.js`, `src/frontend/static/styles.css`, `requirements.txt`, `Dockerfile`, `.github/workflows/ci.yml`, `.env.example`
