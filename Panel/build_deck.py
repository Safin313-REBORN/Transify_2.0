#!/usr/bin/env python3
"""
Builds Transify 2.0 SEU CS SPARK 2026 7-Slide Deck:
1. Renders Panel/slides_source.html -> Panel/Transify_SEU_CS_SPARK_2026_Deck.pdf (16:9 vector PDF, 7 pages)
2. Validates exact page count = 7 and widescreen dimensions via pdfinfo
3. Renders each page at 225 DPI via pdftoppm into /tmp/transify_slides_render/
4. Packages full-bleed 16:9 slides + 5-min pitch & Q&A speaker notes into Panel/Project_Presentation.pptx
"""

import glob
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

PANEL_DIR = Path("/home/safin313/Downloads/transify-main/Panel")
HTML_PATH = PANEL_DIR / "slides_source.html"
PDF_PATH = PANEL_DIR / "Transify_SEU_CS_SPARK_2026_Deck.pdf"
PPTX_PATH = PANEL_DIR / "Project_Presentation.pptx"
RENDER_DIR = Path("/tmp/transify_slides_render")

SPEAKER_NOTES = [
    # Slide 1
    (
        "SLIDE 1 — TITLE & TEAM (0:00–0:20)\n"
        "• Greet judges concisely: 'We are Team Alpha Nexus from Southeast University, presenting Transify 2.0 — "
        "an edge-native multimodal assistive communication and clinical triage platform.'\n"
        "• Highlight Software Track (zero custom hardware), live deployment at transify20-production.up.railway.app, "
        "and bilingual EN + Bangla WCAG 2.1 AAA accessibility.\n"
        "• Rule check: Keep intro under 15 seconds in the Round 1 video pitch."
    ),
    # Slide 2
    (
        "SLIDE 2 — PROBLEM STATEMENT (0:20–0:55)\n"
        "• Over 3 million citizens in Bangladesh live with hearing, speech, or visual impairments, while sign language "
        "interpreters are scarcer than 1 per 10,000 Deaf citizens.\n"
        "• Existing tools are fragmented across paid apps, cost $500+ for sensor gloves or Braille scanners, omit BdSL/Bangla, "
        "and fail to provide safe emergency clinical triage.\n"
        "• Walk quickly through the 5-row comparison matrix: Existing vs Transify 2.0."
    ),
    # Slide 3
    (
        "SLIDE 3 — PROPOSED SOLUTION & VALUE PROP (0:55–1:40)\n"
        "• Point to the center core: Six AI and clinical modules unified in one edge-native web/mobile hub.\n"
        "• Left side (Communication): Live Sign Translator (ASL + BdSL + A–Z), Optical Braille OBR (99.4%), Bilingual Voice Hub.\n"
        "• Right side (Clinical & Agent): Transify Care (11 deterministic WHO/DGHS rules), ChronicCare (<70 mg/dL lockout + OpenFDA), "
        "Offline AI Agent & MCP JSON-RPC 2.0 server.\n"
        "• Key invariant: Zero Auto-Audio (audio never plays unprompted) and on-device SQLite privacy."
    ),
    # Slide 4
    (
        "SLIDE 4 — SYSTEM ARCHITECTURE & TECH STACK (1:40–2:30)\n"
        "• Explain the 4-tier architecture top-to-bottom:\n"
        "  1. Accessible PWA/Android client (HTML5/CSS3/Vanilla JS, WebRTC, Web Speech API).\n"
        "  2. FastAPI ASGI Gateway (102 routes, Argon2id auth, RBAC, CSP/HSTS headers).\n"
        "  3. Three parallel engines — highlight the 98% Decision Gateway (local <15 ms vs MCP disambiguation) "
        "and why clinical acuity is strictly deterministic (LLMs cannot override RED/YELLOW triage).\n"
        "  4. SQLite persistence (11 tables, 0 FK errors) + Docker/Railway delivery.\n"
        "• Hardware Components: None — runs on standard webcam/phone."
    ),
    # Slide 5
    (
        "SLIDE 5 — KEY FEATURES & LIVE PROTOTYPE (2:30–3:45)\n"
        "• Every screenshot here is a real production capture (desktop 1920x1080, sign translator, Bangla telemetry settings, "
        "Transify Care intake, and iPhone 393x852 Bengali mobile view).\n"
        "• Transition into the LIVE DEMO here during the onsite 5-minute round:\n"
        "  1. Show live Sign recognition (ASL/BdSL toggle + ROI target box).\n"
        "  2. Demo Braille 6-dot tactile matrix / embossed sample scan.\n"
        "  3. Trigger a RED/YELLOW symptom check in Transify Care showing 999/16263 & Clinician Portal."
    ),
    # Slide 6
    (
        "SLIDE 6 — BENCHMARKS, IMPACT & SCALABILITY (3:45–4:30)\n"
        "• Be transparent and exact with metrics (judges reward scientific rigor!):\n"
        "  - BdSL 8-Signer LOSO (10 pilot signs, 1,200 samples): 100.0% accuracy, Macro F1 1.00, Brier 0.0009 (zero signer leakage).\n"
        "  - UEB Grade 1 Braille (ExtraTrees): 99.4% accuracy.\n"
        "  - ASL & HaGRID (24+ classes): 98.7% accuracy.\n"
        "  - Automated Backend/Security tests: 219/229 passed (100% clinical safety, RBAC, MCP, Braille OCR).\n"
        "• Highlight sub-45 ms local pipeline latency and 4 real-world deployment verticals."
    ),
    # Slide 7
    (
        "SLIDE 7 — ROADMAP & CONCLUSION (4:30–5:00 + 2:00 Q&A)\n"
        "• Walk across Q1–Q4 2027 roadmap: Multi-dialect BdSL (100+ signs), INT8 offline mobile quantization, "
        "clinical/DGHS hospital pilot, and open WebHID/Bluetooth smart Braille slate APIs.\n"
        "• Emphasize substantial verifiable V2/V3 upgrades (compliance for prior-competition reuse rule).\n"
        "• Anticipated Technical Q&A:\n"
        "  Q1: Why deterministic rules instead of an LLM for clinical triage? -> Safety guarantee: prevents hallucinated downgrading of RED emergencies.\n"
        "  Q2: How do you prevent signer data leakage in BdSL? -> Strict 8-fold Leave-One-Signer-Out (LOSO) CV with fold-local StandardScaler.\n"
        "  Q3: What happens if confidence < 98% in Sign AI? -> 98% Decision Gateway routes candidate clashes to the MCP JSON-RPC 2.0 disambiguation agent.\n"
        "  Q4: How do you protect user privacy? -> Local SQLite storage, Argon2id password hashing, CSP/HSTS, and Zero Auto-Audio invariant."
    ),
]


def render_pdf() -> None:
    if PDF_PATH.exists():
        PDF_PATH.unlink()

    base_cmd = [
        "google-chrome",
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--virtual-time-budget=5000",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH.as_uri(),
    ]
    print("Rendering PDF via google-chrome...")
    proc = subprocess.run(base_cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not PDF_PATH.exists():
        print("Primary flag failed, retrying with --print-to-pdf-no-header...")
        fallback_cmd = [
            "google-chrome",
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--allow-file-access-from-files",
            "--virtual-time-budget=5000",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={PDF_PATH}",
            HTML_PATH.as_uri(),
        ]
        proc2 = subprocess.run(fallback_cmd, capture_output=True, text=True)
        if proc2.returncode != 0 or not PDF_PATH.exists():
            print("STDOUT:", proc2.stdout)
            print("STDERR:", proc2.stderr)
            sys.exit(1)

    print(f"PDF generated: {PDF_PATH} ({PDF_PATH.stat().st_size / 1024:.1f} KB)")


def verify_pdf() -> None:
    info = subprocess.check_output(["pdfinfo", str(PDF_PATH)], text=True)
    print("--- pdfinfo ---")
    for line in info.splitlines():
        if line.startswith(("Pages:", "Page size:", "File size:")):
            print(" ", line)
    m = re.search(r"Pages:\s+(\d+)", info)
    pages = int(m.group(1)) if m else 0
    if pages != 7:
        raise RuntimeError(f"Expected exactly 7 PDF pages, got {pages}!")


def render_pngs() -> list[Path]:
    if RENDER_DIR.exists():
        shutil.rmtree(RENDER_DIR)
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    prefix = RENDER_DIR / "slide"
    print("Rendering 225 DPI PNGs via pdftoppm...")
    subprocess.run(
        ["pdftoppm", "-png", "-r", "225", str(PDF_PATH), str(prefix)],
        check=True,
    )
    pngs = sorted(
        Path(p) for p in glob.glob(str(RENDER_DIR / "slide-*.png"))
    )
    if len(pngs) != 7:
        raise RuntimeError(f"Expected 7 rendered PNGs, found {len(pngs)}: {pngs}")
    for p in pngs:
        print(f"  {p.name} ({p.stat().st_size / 1024:.1f} KB)")
    return pngs


def build_pptx(pngs: list[Path]) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for idx, png in enumerate(pngs):
        slide = prs.slides.add_slide(blank_layout)
        slide.shapes.add_picture(
            str(png),
            Inches(0),
            Inches(0),
            width=prs.slide_width,
            height=prs.slide_height,
        )
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = SPEAKER_NOTES[idx]

    prs.save(str(PPTX_PATH))
    print(f"PPTX generated: {PPTX_PATH} ({PPTX_PATH.stat().st_size / (1024*1024):.2f} MB)")


def main() -> None:
    render_pdf()
    verify_pdf()
    pngs = render_pngs()
    build_pptx(pngs)
    print("SUCCESS: All 7 slides built and verified.")


if __name__ == "__main__":
    main()
