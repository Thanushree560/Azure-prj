"""Generates downloadable advisory reports (PDF and text) for farmers and extension officers."""

from __future__ import annotations

import io
import textwrap
from datetime import datetime, timezone

from PIL import Image, ImageDraw, ImageFont

from knowledge.disease_catalog import DISEASE_CATALOG


def build_text_advisory_report(
    farmer_id: str,
    farmer_name: str,
    village: str,
    class_key: str,
    confidence: float,
    status_code: str,
    inference_source: str,
    farmer_notes: str = "",
) -> str:
    info = DISEASE_CATALOG[class_key]
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "======================================================================",
        "AGRIVISION AZURE — CROP DISEASE IDENTIFICATION & ADVISORY REPORT",
        "ಅಗ್ರಿವಿಷನ್ ಅಜೂರ್ — ಬೆಳೆ ರೋಗ ಗುರುತಿಸುವಿಕೆ ಮತ್ತು ಸಲಹಾ ವರದಿ",
        "======================================================================",
        f"Generated At      : {generated_at}",
        f"Farmer ID / Name  : {farmer_id} — {farmer_name} ({village})",
        f"Inference Engine  : {inference_source}",
        "----------------------------------------------------------------------",
        f"Crop (English)    : {info.crop_en}",
        f"Crop (Kannada)    : {info.crop_kn}",
        f"Condition (EN)    : {info.disease_en}",
        f"Condition (KN)    : {info.disease_kn}",
        f"Pathogen Type     : {info.pathogen_type_en} ({info.causal_agent})",
        f"Model Confidence  : {confidence * 100:.1f}%",
        f"Status            : {status_code.upper()}",
        f"Severity Risk     : {info.severity_risk}",
    ]
    if farmer_notes.strip():
        lines.append(f"Farmer Notes      : {farmer_notes.strip()}")

    lines.extend(
        [
            "",
            "[1] OBSERVED SYMPTOMS / ಕಂಡುಬರುವ ರೋಗ ಲಕ್ಷಣಗಳು",
            *(f"  - {s}" for s in info.symptoms_en),
            *(f"  • {s}" for s in info.symptoms_kn),
            "",
            "[2] RECOMMENDED PREVENTIVE PRACTICES / ತಡೆಗಟ್ಟುವ ಕ್ರಮಗಳು",
            *(f"  - {p}" for p in info.prevention_en),
            *(f"  • {p}" for p in info.prevention_kn),
            "",
            "[3] FIELD SANITATION / ಜಮೀನು ಸ್ವಚ್ಛತಾ ಕ್ರಮಗಳು",
            *(f"  - {s}" for s in info.sanitation_en),
            *(f"  • {s}" for s in info.sanitation_kn),
            "",
            "[4] IMPORTANT ADVISORY DISCLAIMER / ಪ್ರಮುಖ ಸೂಚನೆ",
            f"  EN: {info.caution_en}",
            f"  KN: {info.caution_kn}",
            "======================================================================",
        ]
    )
    return "\n".join(lines)


def _load_font(size: int, bold: bool = False) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = (
        ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
        if bold
        else ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def build_pdf_advisory_report(
    farmer_id: str,
    farmer_name: str,
    village: str,
    class_key: str,
    confidence: float,
    status_code: str,
    inference_source: str,
    farmer_notes: str = "",
) -> bytes:
    """Render a clean A4 PDF advisory report using Pillow's built-in PDF writer."""
    info = DISEASE_CATALOG[class_key]
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    width, height = 1240, 1754
    page = Image.new("RGB", (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(page)

    font_title = _load_font(34, bold=True)
    font_sub = _load_font(20, bold=False)
    font_h2 = _load_font(24, bold=True)
    font_body = _load_font(20, bold=False)
    font_bold = _load_font(20, bold=True)

    # Emerald header banner
    draw.rectangle((0, 0, width, 165), fill=(15, 81, 50))
    draw.text((60, 42), "AgriVision Azure — Crop Disease Advisory Report", fill=(255, 255, 255), font=font_title)
    draw.text((60, 96), f"Generated: {generated_at}  |  Engine: {inference_source}", fill=(215, 240, 225), font=font_sub)

    y = 200
    # Summary card
    draw.rounded_rectangle((60, y, width - 60, y + 235), radius=14, fill=(242, 248, 244), outline=(200, 225, 210), width=2)
    draw.text((88, y + 22), f"Farmer: {farmer_name} ({farmer_id}) — {village}", fill=(23, 42, 30), font=font_bold)
    draw.text((88, y + 60), f"Crop: {info.crop_en}    |    Condition: {info.disease_en}", fill=(15, 81, 50), font=font_h2)
    draw.text((88, y + 102), f"Pathogen: {info.pathogen_type_en} ({info.causal_agent})", fill=(50, 70, 58), font=font_body)
    draw.text((88, y + 138), f"Model Confidence: {confidence * 100:.1f}%    |    Status: {status_code.upper()}    |    Risk: {info.severity_risk}", fill=(23, 42, 30), font=font_bold)
    if farmer_notes.strip():
        notes_wrapped = textwrap.shorten(f"Farmer Notes: {farmer_notes.strip()}", width=95, placeholder="...")
        draw.text((88, y + 178), notes_wrapped, fill=(75, 95, 82), font=font_sub)

    y += 275

    def draw_section(title: str, items: list[str], curr_y: int) -> int:
        draw.text((60, curr_y), title, fill=(15, 81, 50), font=font_h2)
        curr_y += 38
        draw.line((60, curr_y, width - 60, curr_y), fill=(210, 228, 216), width=2)
        curr_y += 16
        for item in items:
            wrapped = textwrap.wrap(f"• {item}", width=88)
            for line in wrapped:
                draw.text((74, curr_y), line, fill=(30, 45, 35), font=font_body)
                curr_y += 30
            curr_y += 6
        return curr_y + 18

    y = draw_section("1. Observed Symptoms", info.symptoms_en, y)
    y = draw_section("2. Recommended Preventive & Management Practices", info.prevention_en, y)
    y = draw_section("3. Field Sanitation Recommendations", info.sanitation_en, y)

    # Caution box at bottom
    draw.rounded_rectangle((60, y + 10, width - 60, min(y + 135, height - 60)), radius=12, fill=(254, 247, 230), outline=(235, 195, 110), width=2)
    draw.text((84, y + 26), "Important Advisory Notice:", fill=(146, 64, 14), font=font_bold)
    caution_lines = textwrap.wrap(info.caution_en, width=92)
    cy = y + 58
    for line in caution_lines[:2]:
        draw.text((84, cy), line, fill=(120, 53, 15), font=font_sub)
        cy += 26

    buf = io.BytesIO()
    page.save(buf, format="PDF", resolution=150.0)
    return buf.getvalue()
