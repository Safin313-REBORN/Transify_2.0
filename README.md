# Transify 2.0 — AI-Powered Accessible Multi-Modal Communication & Clinical Triage Platform

[![AI Builders Congress Hackathon](https://img.shields.io/badge/Hackathon-AI%20Builders%20Congress-ff6b35?style=for-the-badge)](README.md)
[![Live Deployment](https://img.shields.io/badge/Live%20App-Railway%20Online-22c55e?style=for-the-badge)](https://transify20-production.up.railway.app)
[![API Docs](https://img.shields.io/badge/API%20Docs-Swagger%20UI-009688?style=for-the-badge)](https://transify20-production.up.railway.app/docs)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-ASGI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Accessibility](https://img.shields.io/badge/WCAG%202.1-AAA%20Compliant-8338ec?style=for-the-badge)](docs/WEBSITE_AND_SECURITY_REPORT.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-ffcb05?style=for-the-badge)](README.md)

> **Tagline:** *Breaking Communication Barriers through Artificial Intelligence.*  
> **Status:** Production Ready · 6 Modules Deployed · 102 API & Web Routes · Security & QA Verified  
> **Live Deployment:** [https://transify20-production.up.railway.app](https://transify20-production.up.railway.app) · [Swagger API Docs](https://transify20-production.up.railway.app/docs) · [Health Check](https://transify20-production.up.railway.app/api/health) · [Project & Security Report (.docx)](docs/Transify_2.0_Project_and_Security_Report.docx) · [Markdown Report](docs/WEBSITE_AND_SECURITY_REPORT.md)

---

## 🎬 Transify 2.0 — Final Film

Watch the official **Transify 2.0** showcase film demonstrating live Sign Language translation (ASL & BdSL), Optical Braille Recognition, Speech-to-Text / Text-to-Speech, Transify Care clinical triage, and the offline-first AI Chatbot:

- **Watch / Download Final Film:** [TRANSIFY_2_0_FINAL_FILM.mp4](pitch-production/TRANSIFY_2_0_FINAL_FILM.mp4) (`1920×1080` Full HD · `24 fps` · `H.264 / AAC` · `2m 49s`)
- **Production Assets:** [Storyboard](pitch-production/storyboard.md) · [Narration](pitch-production/narration.md) · [Demo Script](pitch-production/demo-script.md)

<video src="https://github.com/Safin313-REBORN/Transify_2.0/raw/main/pitch-production/TRANSIFY_2_0_FINAL_FILM.mp4" controls width="100%"></video>

---

## 🌟 Executive Overview

**Transify 2.0** is an all-in-one, multi-modal assistive communication and clinical decision-support platform engineered to empower individuals who are Deaf, hard-of-hearing, blind, visually impaired, non-verbal, or managing chronic conditions.

Transify 2.0 integrates **six dedicated AI and clinical modules** with zero cloud lock-in and a strict **Zero Auto-Audio privacy invariant**:
1. **Live Hand Sign & Gesture Translator (ASL & BdSL):** Real-time computer vision engine recognizing 24+ communicative words, full manual A-Z fingerspelling, and Bengali Sign Language (BdSL) with Camera Target Box containment, 3-frame rolling consensus, and an ultra-fast 98% Decision Gateway.
2. **Optical Braille Recognition & Generator (UEB Grade 1):** Optical Braille Recognition (OBR) pipeline powered by a 99.4% accuracy ExtraTrees classifier, CLAHE normalizer, strict ICEB 2024 compliance, an interactive 6-dot tactile matrix explorer, and bidirectional text-to-Braille synthesis.
3. **Real-Time Speech-to-Text (STT):** Live continuous voice captioning with real-time interim display and one-click copy or speech playback.
4. **Natural Text-to-Speech (TTS):** Multi-lingual speech synthesis via Web Speech API with automatic audio fallback and user-gesture activation.
5. **Transify Care & Clinical Decision Support:** Safety-first triage engine adhering to WHO Interagency Integrated Triage protocols, Merck Manuals clinical guidelines, emergency red-flag escalations, Zipline medical drone delivery integration, ChronicCare insulin dosage safety calculators (with non-negative correction bounds), and OpenFDA polypharmacy interaction alerts.
6. **Multimodal AI Chatbot Agent & MCP Server:** Offline-first trained assistive knowledge agent with semantic intent classification, domain fine-tuning, and full compliance with the **Model Context Protocol (MCP)** specification (JSON-RPC 2.0).

---

## 🎯 Main Features & Capabilities

### 1. ✋ Hand Sign Recognition Engine (ASL & BdSL)
- **24+ Communicative Classes:** `CALL`, `DISLIKE`, `FIST`, `FOUR`, `HELLO`, `HELP`, `I_LOVE_YOU`, `LIKE`, `MUTE`, `NO`, `OK`, `ONE`, `PALM`, `PEACE`, `PEACE_INVERTED`, `ROCK`, `STOP`, `STOP_INVERTED`, `THANK_YOU`, `THREE`, `THREE2`, `TWO_UP`, `TWO_UP_INVERTED`, `YES`.
- **BdSL & ASL Bilingual Toggle:** Native support for both American Sign Language and Bangladesh Sign Language gloss translation.
- **Manual Alphabet Fingerspelling (A-Z):** Full 26-letter fingerspelling recognizer with live word assembler and auto-space detection.
- **Strict Target Box (ROI) Containment:** Inference only executes when hands are inside the guide box.
- **98% Decision Gateway:**
  - Confidence $\ge 0.98$: Local trained model answers directly ($< 15\text{ ms}$).
  - Confidence $< 0.98$: Automatically engages the **MCP Server Disambiguation Agent** to resolve candidate clashes.

### 2. ⠃⠗ Optical Braille Translation (OBR - UEB Grade 1)
- **High-Accuracy Vision Pipeline:** 99.4% dot pattern recognition on embossed paper documents.
- **Interactive 6-Dot Tactile Matrix:** Real-time dot toggle explorer mapping tactile pins to Unicode Braille, ASCII, and Bengali Bharati equivalents.
- **Bidirectional Text-to-Braille Generator:** Generates formatted UEB Grade 1 Braille cells and BRF downloadable files from English or Bengali text.
- **Direct Output Actions:** Spoken text (TTS), 1-click clipboard copy, and formatted `.txt` / `.brf` download.

### 3. 🎙️ Speech-to-Text (STT) & 🔊 Text-to-Speech (TTS)
- **Live Captions Hub:** Real-time speech recognition supporting English (US/UK) and Bengali (`bn-BD`).
- **Zero Auto-Audio Guarantee:** Strict compliance ensuring audio never plays automatically without explicit, deliberate user interaction.

### 4. 🏥 Transify Care & Clinical Decision Support
- **WHO & DGHS Emergency Triage:** Multi-tier clinical triage prioritizing RED emergency red flags > YELLOW urgent symptoms > ROUTINE GREEN.
- **Bangladesh Emergency Escalation:** Direct one-touch links for National Emergency (`999`) and Health Helpline (`16263`).
- **Zipline Medical Drone Delivery:** Coordinates emergency cold-chain aerial logistics for antivenom, O-negative blood, and vaccines.
- **ChronicCare Insulin Dosage Safeguards:** Net carb and ISF calculation with mandatory ability-to-swallow assessments, mild/severe hypoglycemia lockouts, and non-negative correction bounds.
- **OpenFDA Polypharmacy Alerts:** Automated drug-drug interaction warning checks.

### 5. 🤖 Multimodal AI Chatbot & MCP Server
- **Standard Model Context Protocol (MCP):** JSON-RPC 2.0 endpoints at `/api/mcp` and `/mcp` supporting `initialize`, `tools/list`, `tools/call`, and `ping`.
- **Exposed MCP Tools:**
  - `resolve_sign_ambiguity`: Kinematic sign disambiguation.
  - `resolve_braille_ambiguity`: Optical Braille state resolution.
  - `triage_symptom`: WHO-guided clinical symptom evaluation.
  - `calculate_insulin_correction`: Clinically safe bolus calculation.
  - `check_polypharmacy`: OpenFDA medication contraindication check.
  - `chat_assistive_agent`: Multimodal offline knowledge retrieval.

---

## 🛠️ Technology Stack

- **Backend Framework:** [FastAPI](https://fastapi.tiangolo.com/) (ASGI) & [Uvicorn](https://www.uvicorn.org/) for async real-time endpoints.
- **Data Validation & Settings:** [Pydantic v2](https://docs.pydantic.dev/) for robust payload serialization.
- **Machine Learning & Vision:**
  - [Google MediaPipe](https://developers.google.com/mediapipe) (`HandLandmarker`) for 3D landmark localization.
  - [Scikit-learn](https://scikit-learn.org/) (ExtraTrees and Random Forest classifiers).
  - [OpenCV](https://opencv.org/) (`opencv-python-headless`) for image preprocessing and CLAHE.
  - [NumPy](https://numpy.org/) & [Pandas](https://pandas.pydata.org/) for vector mathematics.
- **Security & Authentication:**
  - [Argon2id](https://pypi.org/project/argon2-cffi/) password hashing with cryptographically secure salts.
  - HttpOnly, SameSite=Lax session management.
  - CSRF header protection (`X-Transify-CSRF`) and rate limiting.
  - GDPR Article 17 permanent account deletion endpoint.
- **Frontend & Accessibility:**
  - Semantic HTML5 & responsive modular CSS3 with WCAG 2.1 AAA high-contrast theme support.
  - Zero heavy frontend frameworks: Pure Vanilla JavaScript (ES6+).
  - Web Speech API for native browser speech synthesis and recognition.
- **Local Persistence:** SQLite (`data/transify.db`) with SHA-256 integrity validation.
- **Testing:** [pytest](https://docs.pytest.org/) suite covering clinical safety, audio privacy regressions, and MCP protocols.

---

## 🏆 AI Builders Congress Hackathon — Judge's 2-Minute Live Demo Guide

- **Event:** AI Builders Congress Hackathon  
- **Track Focus:** AI for Social Good · Healthcare, Accessibility & Agentic AI (MCP)  
- **Live App:** [https://transify20-production.up.railway.app](https://transify20-production.up.railway.app)

Test all core capabilities on the live deployment in under 2 minutes:
1. **Sign Translator (`/sign`):** Open **Sign Translator**, toggle between **ASL** and **BdSL**, and test live hand-landmark recognition or A–Z fingerspelling with the 98% Decision Gateway.
2. **Optical Braille Recognition (`/braille`):** Select any built-in Braille sample (`braille_book.jpg`, `braille_closeup.jpg`) or toggle the **6-dot tactile matrix** to decode UEB Grade 1 and export `.txt` / `.brf`.
3. **Transify Care Clinical Triage (`/care`):** Submit a critical symptom (e.g. `"crushing chest pain"`) to observe deterministic **RED** emergency escalation (`999` / `16263`), or a mild symptom to see **GREEN** routine routing.
4. **Offline AI Chatbot (`/chat`) & Voice (`/voice`):** Ask a question in English or Bengali (`bn-BD`) and test Speech-to-Text / Text-to-Speech (with strict Zero Auto-Audio enforcement).
5. **Interactive API & MCP Server (`/docs`):** Inspect **102 live endpoints** at [`/docs`](https://transify20-production.up.railway.app/docs) and MCP JSON-RPC 2.0 tools at `/api/mcp/tools`.

---

## 🌍 Social Impact, Scalability & SDG Alignment

- **UN SDG 3 (Good Health & Well-Being):** Deterministic WHO/Merck emergency triage, Bangladesh `999` / `16263` escalation, Zipline cold-chain drone dispatch, and ChronicCare insulin/polypharmacy safeguards.
- **UN SDG 10 (Reduced Inequalities):** Bridges communication for Deaf, hard-of-hearing (ASL & BdSL), blind/visually impaired (UEB Grade 1 Braille), and non-verbal communities in low-bandwidth regions.
- **Offline-First Edge Architecture:** Runs locally on commodity CPUs (`< 15 ms` high-confidence gateway) without mandatory cloud API lock-in, preserving user privacy.

---

## 🏛️ System Architecture

```mermaid
flowchart TB
    UI["WCAG 2.1 AAA Web App (HTML5 / CSS3 / Vanilla ES6+) & Android TWA"]
    API["FastAPI ASGI Backend (102 Routes) + Security Middleware (CSP, HSTS, CSRF, Argon2id)"]

    subgraph MODULES["6 Core AI & Clinical Modules"]
        M1["1. Sign AI\nMediaPipe + 24 ASL/BdSL\nA-Z Fingerspelling"]
        M2["2. Braille OBR\nCLAHE + ExtraTrees\nUEB Grade 1 & BRF"]
        M3["3. Voice Hub\nWeb Speech STT/TTS\nZero Auto-Audio"]
        M4["4. Transify Care\nWHO/Merck Triage\nChronicCare & Zipline"]
        M5["5. AI Chatbot\nOffline Knowledge\nEnglish & Bengali"]
    end

    GATE{"98% Decision Gateway"}
    MCP["MCP Server (JSON-RPC 2.0)\n/api/mcp & /mcp"]
    DB[("SQLite (data/transify.db)\nSHA-256 Audit Hash Chain")]

    UI --> API
    API --> MODULES
    M1 --> GATE
    M2 --> GATE
    GATE -->|">= 98% Confidence (<15ms)"| API
    GATE -->|"< 98% Ambiguous"| MCP
    MCP --> API
    API --> DB
```

---

## 🚀 Quickstart & Installation

### Prerequisites
- Python 3.10+ (Tested on Python 3.11, 3.12)
- Modern web browser (Chrome, Edge, Firefox, Safari)
- Webcam and microphone (for Sign Language and STT modules)

### 1. Clone & Set Up Environment

```bash
git clone https://github.com/Safin313-REBORN/Transify_2.0.git
cd Transify_2.0

# Create and activate virtual environment
python -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

#### Available Environment Variables:
- `SIGN_CONFIDENCE_THRESHOLD`: Confidence cutoff (default `0.98`). Predictions below route to MCP resolver.
- `BRAILLE_CONFIDENCE_THRESHOLD`: Cutoff for optical Braille recognition.
- `OPENAI_API_KEY`: *(Optional)* API key for cloud LLM vision models.
- `GEMINI_API_KEY`: *(Optional)* API key for Google Gemini model disambiguation.
- `MCP_SERVER_URL`: *(Optional)* Custom endpoint URL for external MCP server resolvers.

### 3. Run the Application Locally

```bash
python run_server.py --host 0.0.0.0 --port 8000
```

Navigate to:
- **Main Application:** [http://localhost:8000/](http://localhost:8000/)
- **Live Sign Translator:** [http://localhost:8000/#sign](http://localhost:8000/#sign)
- **Braille Document Translator:** [http://localhost:8000/#braille](http://localhost:8000/#braille)
- **Transify Care Portal:** [http://localhost:8000/#care](http://localhost:8000/#care)
- **Speech to Text:** [http://localhost:8000/#stt](http://localhost:8000/#stt)
- **Text to Speech:** [http://localhost:8000/#tts](http://localhost:8000/#tts)
- **Interactive API Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **MCP Server Endpoints:** [http://localhost:8000/api/mcp](http://localhost:8000/api/mcp)

---

## 💻 Automated Testing & Verification

Run the comprehensive pytest test suite (62+ tests):

```bash
pytest tests/ -v
```

Test Coverage Includes:
- `test_zero_auto_audio_regression.py`: Enforces zero automated audio playback without explicit user consent.
- `test_care_browser.py`: Verifies browser triage, XSS sanitization, and offline safety.
- `test_chatbot.py`: Verifies emergency red-flag handling, fine-tuning, and domain retrieval.
- `test_clinical_safety_matrix.py`: Verifies clinical bounds, IDOR prevention, and CSRF protection.
- `test_mcp_protocol.py`: Verifies Model Context Protocol (MCP) JSON-RPC 2.0 handshake and tools.

---

## 📂 Repository Structure

```
Transify_2.0/
├── android/                    # Android WebView / TWA mobile wrapper & Gradle build
├── assets/                     # MediaPipe hand_landmarker.task & runtime assets
├── data/                       # Datasets, annotations, SQLite database (SHA-256 verified)
│   ├── braille/                # Braille character samples and splits
│   ├── sign/                   # Sign landmark data and splits
│   └── transify.db             # Local SQLite database
├── docs/                       # Technical documentation, PRDs, and architecture specs
├── models/                     # Trained model artifacts and manifests
│   ├── braille/                # Braille cell localizer & 6-dot classifier
│   └── sign/                   # HaGRID & ASL 24-class models
├── pitch-production/           # Official final film (TRANSIFY_2_0_FINAL_FILM.mp4) & scripts
├── QA-REPORT/                  # SQA, security audit, bug reports, and test summaries
├── src/                        # Core source code
│   ├── api/                    # FastAPI endpoints, MCP routers, TTS engines
│   ├── braille/                # OBR vision pipeline and UEB decoder
│   ├── care/                   # WHO/Merck clinical triage, ChronicCare, RAG
│   ├── chatbot/                # Multi-domain trained AI chatbot agent
│   ├── database/               # SQLite schemas, Argon2 auth, and backups
│   ├── frontend/               # Accessible single-page web app (HTML/CSS/JS)
│   └── sign/                   # MediaPipe tracker, fingerspelling, MCP resolver
├── tests/                      # Automated test suites
├── Dockerfile                  # Application container definition
├── requirements.txt            # Python dependencies
├── run_server.py               # Standalone production server launcher
└── README.md                   # Platform documentation
```

---

## ♿ Accessibility Compliance (WCAG 2.1 AAA)

- **Theme Palette:** High-contrast purple aesthetic (`#8338ec`) and sunshine gold (`#ffcb05`) with full dark/light mode toggle.
- **Screen Reader Announcements:** Dedicated `aria-live="polite"` regions for real-time auditory notifications.
- **Zero Heavy Frameworks:** Pure vanilla JavaScript and modular CSS for lightweight, zero-latency execution.
- **Privacy-First:** Translations, medical inquiries, and sessions remain strictly protected.

---

## 📄 Documentation, Security & QA Reports

| Document | Scope & Contents | Link |
|---|---|---|
| **Full Project & Security Report (.docx)** | Word report covering Concept, Idea, Problem, Solution, Tools, Data Taken, Test Cases, Live Website Situation, Lackings & Security Checkup | [docs/Transify_2.0_Project_and_Security_Report.docx](docs/Transify_2.0_Project_and_Security_Report.docx) |
| **Website & Security Report (.md)** | Full website route map (102 routes), live Railway header checkup, security controls, and recommendations | [docs/WEBSITE_AND_SECURITY_REPORT.md](docs/WEBSITE_AND_SECURITY_REPORT.md) |
| **Security Audit Report** | SQLi, XSS, CSRF, Argon2id, RBAC/IDOR, path traversal, and audit hash-chain verification | [QA-REPORT/SECURITY-AUDIT.md](QA-REPORT/SECURITY-AUDIT.md) |
| **SQA Report** | Comprehensive software quality assurance findings and system verification | [QA-REPORT/SQA-REPORT.md](QA-REPORT/SQA-REPORT.md) |
| **Executive Test Summary** | Automated test execution metrics (219/229 backend/API/security tests passed) | [QA-REPORT/TEST-SUMMARY.md](QA-REPORT/TEST-SUMMARY.md) |
| **Bug Report & Test Cases** | Detailed bug log and test case matrix | [QA-REPORT/BUG-REPORT.md](QA-REPORT/BUG-REPORT.md) · [QA-REPORT/TEST-CASES.md](QA-REPORT/TEST-CASES.md) |
| **Architecture & PRD V2** | System architecture V2, product requirements, and roadmap | [docs/SYSTEM_ARCHITECTURE_V2.md](docs/SYSTEM_ARCHITECTURE_V2.md) · [docs/TRANSIFY_PRD_V2.md](docs/TRANSIFY_PRD_V2.md) |
| **Sign & Braille Specs** | API specs, model cards, and evaluation reports | [docs/SIGN_API_SPECIFICATION.md](docs/SIGN_API_SPECIFICATION.md) · [docs/BRAILLE_API_SPECIFICATION.md](docs/BRAILLE_API_SPECIFICATION.md) |
| **Transify Care Docs** | Clinical PRD, triage safety, privacy, and RAG design | [docs/TRANSIFY_CARE_PRD.md](docs/TRANSIFY_CARE_PRD.md) · [docs/TRANSIFY_CARE_TRIAGE_SAFETY.md](docs/TRANSIFY_CARE_TRIAGE_SAFETY.md) |
| **Complete Technical Audit** | End-to-end engineering and AI prompt documentation | [TRANSIFY_2_0_COMPLETE_TECHNICAL_AUDIT.md](TRANSIFY_2_0_COMPLETE_TECHNICAL_AUDIT.md) |
| **Android Mobile Guide** | WebView / TWA Android build instructions | [ANDROID_BUILD_GUIDE.md](ANDROID_BUILD_GUIDE.md) |

---

## 👥 Team Alpha Nexus — Contributors

- **Team:** **Alpha Nexus**
- **Saharia Hassan Safin** ([Safin313-REBORN](https://github.com/Safin313-REBORN)) — Development, Deployment, Security Hardening & Full-Stack Integration
- **Md. Abrar Afick Saad** ([Abrarafick](https://github.com/Abrarafick)) — Development, Core Transify App Architecture, ML Pipelines & Documentation

---

## 📄 License & Acknowledgments

- **License:** [MIT License](LICENSE). Free for educational, research, and assistive deployment.
- **HaGRID Dataset:** Kapitanov et al. (HAnd Gesture Recognition Image Dataset).
- **ICEB Standards:** Unified English Braille (UEB) Rules, 3rd Edition (2024).
- **MediaPipe:** Google MediaPipe HandLandmarker.
- **Clinical Sources:** WHO Interagency Integrated Triage & Merck Manuals Consumer Edition.
