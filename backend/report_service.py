"""
RogNiti — Downloadable PDF Assessment Report Service
Uses fpdf2 with bundled NotoSans + NotoSansDevanagari fonts (HarfBuzz shaping)
so both English and Hindi (Devanagari) PDF reports render cleanly.
Stamps "Informational assessment only — not a medical diagnosis or prescription."
on EVERY page.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from fpdf import FPDF

from symptom_catalogue import SYMPTOM_BY_ID

FONTS_DIR = Path(__file__).resolve().parent / "fonts"

FOOTER_EN = "Informational assessment only — not a medical diagnosis or prescription."
FOOTER_HI = "केवल सूचनात्मक मूल्यांकन — यह चिकित्सीय निदान या दवा का पर्चा नहीं है।"

AGE_LABELS = {
    "under_18": ("Under 18", "18 वर्ष से कम"),
    "18_39": ("18–39 years", "18–39 वर्ष"),
    "40_59": ("40–59 years", "40–59 वर्ष"),
    "60_plus": ("60+ years", "60+ वर्ष"),
}
DURATION_LABELS = {
    "today": ("Started today", "आज शुरू हुआ"),
    "1_3_days": ("1–3 days", "1–3 दिन"),
    "4_7_days": ("4–7 days", "4–7 दिन"),
    "1_2_weeks": ("1–2 weeks", "1–2 सप्ताह"),
    "more_than_2_weeks": ("More than 2 weeks", "2 सप्ताह से अधिक"),
}
SEVERITY_LABELS = {
    "mild": ("Mild", "हल्का"),
    "moderate": ("Moderate", "मध्यम"),
    "severe": ("Severe", "गंभीर"),
}


class RogNitiPDF(FPDF):
    def __init__(self, lang: str = "en") -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.lang = "hi" if lang == "hi" else "en"
        self.set_auto_page_break(auto=True, margin=22)

        # Register Unicode TTF fonts
        en_reg = FONTS_DIR / "NotoSans-Regular.ttf"
        en_bold = FONTS_DIR / "NotoSans-Bold.ttf"
        hi_reg = FONTS_DIR / "NotoSansDevanagari-Regular.ttf"
        hi_bold = FONTS_DIR / "NotoSansDevanagari-Bold.ttf"

        self.has_hi = hi_reg.exists() and hi_bold.exists()
        self.add_font("NotoEN", "", str(en_reg))
        self.add_font("NotoEN", "B", str(en_bold))
        if self.has_hi:
            self.add_font("NotoHI", "", str(hi_reg))
            self.add_font("NotoHI", "B", str(hi_bold))
            try:
                self.set_text_shaping(True)
            except Exception:
                pass

    def use_body_font(self, bold: bool = False, size: int = 10, force_en: bool = False) -> None:
        family = "NotoHI" if (self.lang == "hi" and self.has_hi and not force_en) else "NotoEN"
        self.set_font(family, "B" if bold else "", size)

    def footer(self) -> None:
        self.set_y(-16)
        self.set_draw_color(209, 224, 219)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(2)
        self.set_text_color(79, 99, 96)
        if self.lang == "hi" and self.has_hi:
            self.use_body_font(size=8)
            self.cell(0, 5, FOOTER_HI, align="C")
        else:
            self.use_body_font(size=8, force_en=True)
            self.cell(0, 5, f"{FOOTER_EN}   |   Page {self.page_no()}", align="C")
        if self.lang == "hi" and self.has_hi:
            self.ln(4)
            self.use_body_font(size=7, force_en=True)
            self.cell(0, 4, f"{FOOTER_EN}  |  Page {self.page_no()}", align="C")


def _safe_text(val: Any) -> str:
    return str(val or "").strip()


def generate_assessment_pdf(assessment: dict[str, Any], language: str = "en") -> bytes:
    lang = "hi" if language == "hi" else "en"
    pdf = RogNitiPDF(lang=lang)
    pdf.set_margins(15, 16, 15)
    pdf.add_page()

    # Header bar
    pdf.set_fill_color(15, 118, 110)  # calm clinical teal
    pdf.rect(0, 0, 210, 24, "F")
    pdf.set_xy(15, 7)
    pdf.set_text_color(255, 255, 255)
    pdf.use_body_font(bold=True, size=15, force_en=True)
    pdf.cell(90, 9, "RogNiti")
    pdf.use_body_font(size=9)
    subtitle = "लक्षण आधारित स्वास्थ्य मूल्यांकन सारांश" if lang == "hi" else "Symptom-Based Health Assessment Summary"
    pdf.cell(0, 9, subtitle, align="R")

    pdf.set_y(30)
    pdf.set_text_color(20, 36, 33)

    # Disclaimer box at top
    pdf.set_fill_color(244, 250, 247)
    pdf.set_draw_color(180, 210, 200)
    pdf.use_body_font(size=9)
    disclaimer_text = (
        "महत्वपूर्ण सूचना: यह रिपोर्ट केवल शैक्षिक और सूचनात्मक निर्णय-सहायता सारांश है। "
        "यह चिकित्सीय निदान, उपचार या दवा का पर्चा नहीं है और किसी योग्य डॉक्टर का विकल्प नहीं है।"
        if lang == "hi"
        else "Important Notice: This report is an informational decision-support summary only. "
        "It is NOT a confirmed medical diagnosis, prescription, or substitute for a qualified healthcare professional."
    )
    pdf.multi_cell(180, 5.5, disclaimer_text, border=1, fill=True)
    pdf.ln(5)

    # Timestamp & urgency metadata
    created_raw = _safe_text(assessment.get("timestamp")) or datetime.utcnow().isoformat()
    safety = assessment.get("safety") or {}
    urgency = _safe_text(safety.get("urgency_level") or "standard")
    versions = assessment.get("versions") or {}

    pdf.use_body_font(bold=True, size=10)
    pdf.cell(90, 6, ("तिथि / समय: " if lang == "hi" else "Generated: ") + created_raw[:19].replace("T", " ") + " UTC")
    urgency_map = {
        "emergency": ("आपातकालीन चेतावनी", "EMERGENCY WARNING"),
        "caution": ("सावधानी / चिकित्सकीय जांच", "Caution — Prompt Review"),
        "standard": ("कोई आपातकालीन संकेत नहीं बताया गया", "No Urgent Warning Signs Reported"),
    }
    u_lbl = urgency_map.get(urgency, urgency_map["standard"])[0 if lang == "hi" else 1]
    if urgency == "emergency":
        pdf.set_text_color(185, 28, 28)
    elif urgency == "caution":
        pdf.set_text_color(180, 83, 9)
    else:
        pdf.set_text_color(15, 118, 110)
    pdf.cell(90, 6, u_lbl, align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(20, 36, 33)
    pdf.ln(3)

    # Emergency warning banner if triggered
    if safety.get("emergency_triggered"):
        pdf.set_fill_color(254, 242, 242)
        pdf.set_draw_color(220, 38, 38)
        pdf.set_text_color(153, 27, 27)
        pdf.use_body_font(bold=True, size=11)
        em_head = "आपातकालीन चेतावनी — तुरंत चिकित्सा सहायता लें" if lang == "hi" else "Emergency Warning — Seek Immediate Medical Care"
        pdf.multi_cell(180, 7, em_head, border=1, fill=True)
        pdf.set_text_color(20, 36, 33)
        pdf.use_body_font(size=9)
        for rule in safety.get("triggered_rules", []):
            title = rule["title_hi"] if lang == "hi" else rule["title_en"]
            reason = rule["reason_hi"] if lang == "hi" else rule["reason_en"]
            action = rule["action_hi"] if lang == "hi" else rule["action_en"]
            pdf.ln(2)
            pdf.use_body_font(bold=True, size=9)
            pdf.multi_cell(180, 5.5, f"• {title}")
            pdf.use_body_font(size=9)
            pdf.multi_cell(180, 5, f"  {reason} {action}")
        pdf.ln(2)
        eg = safety.get("emergency_guidance") or {}
        pdf.use_body_font(bold=True, size=9)
        pdf.multi_cell(180, 5.5, eg.get("general_hi" if lang == "hi" else "general_en", ""))
        pdf.ln(5)

    # Reported Symptoms & Context
    inp = assessment.get("input") or {}
    ctx = inp.get("context") or {}
    sym_ids = inp.get("symptom_ids") or []
    pdf.use_body_font(bold=True, size=11)
    pdf.cell(0, 7, "1. बताए गए लक्षण व संदर्भ" if lang == "hi" else "1. Reported Symptoms & Context", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(214, 228, 223)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(2)

    pdf.use_body_font(size=9)
    sym_labels = []
    for sid in sym_ids:
        meta = SYMPTOM_BY_ID.get(sid)
        if meta:
            sym_labels.append(meta["label_hi"] if lang == "hi" else meta["label_en"])
        else:
            sym_labels.append(sid)
    pdf.multi_cell(180, 5.5, ("लक्षण: " if lang == "hi" else "Symptoms: ") + ", ".join(sym_labels))

    idx = 1 if lang == "hi" else 0
    age_txt = AGE_LABELS.get(ctx.get("age_band", ""), (ctx.get("age_band", "N/A"), ctx.get("age_band", "N/A")))[idx]
    dur_txt = DURATION_LABELS.get(ctx.get("duration", ""), (ctx.get("duration", "N/A"), ctx.get("duration", "N/A")))[idx]
    sev_txt = SEVERITY_LABELS.get(ctx.get("severity", ""), (ctx.get("severity", "N/A"), ctx.get("severity", "N/A")))[idx]
    ctx_line = (
        f"आयु वर्ग: {age_txt}   |   अवधि: {dur_txt}   |   गंभीरता: {sev_txt}"
        if lang == "hi"
        else f"Age band: {age_txt}   |   Duration: {dur_txt}   |   Severity: {sev_txt}"
    )
    pdf.ln(1)
    pdf.multi_cell(180, 5.5, ctx_line)
    pdf.ln(4)

    # ML Result (only when no emergency override)
    prediction = assessment.get("prediction")
    if prediction and not safety.get("emergency_triggered"):
        pdf.use_body_font(bold=True, size=11)
        pdf.cell(0, 7, "2. संभावित स्थिति (मॉडल परिणाम — निदान नहीं)" if lang == "hi" else "2. Possible Condition Output (Not a Diagnosis)", new_x="LMARGIN", new_y="NEXT")
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(2)

        if prediction.get("inconclusive"):
            pdf.use_body_font(bold=True, size=10)
            pdf.multi_cell(180, 6, "परिणाम अनिर्णायक (विश्वसनीय निष्कर्ष नहीं निकाला जा सका)" if lang == "hi" else "Result: Inconclusive — unable to determine a reliable output.")
            pdf.use_body_font(size=9)
            reasons = prediction.get("inconclusive_reasons_hi" if lang == "hi" else "inconclusive_reasons_en", [])
            for r in reasons:
                pdf.multi_cell(180, 5, f"• {r}")
        else:
            cond = _safe_text(prediction.get("primary_possible_condition"))
            cond_hi = _safe_text(assessment.get("condition_label_hi")) or cond
            pdf.use_body_font(bold=True, size=10)
            prefix = "संभावित पैटर्न: " if lang == "hi" else "Your answers may be consistent with: "
            pdf.multi_cell(180, 6, prefix + (cond_hi if lang == "hi" else cond))
            pdf.use_body_font(size=9)
            summary = _safe_text(assessment.get("summary_hi" if lang == "hi" else "summary_en"))
            if summary:
                pdf.multi_cell(180, 5.5, summary)

        # Dual-model transparency summary
        models = prediction.get("models") or {}
        rf = models.get("random_forest") or {}
        dt = models.get("decision_tree") or {}
        agree_map = {
            "agree": ("दोनों मॉडल सहमत", "Models agree"),
            "partial_agree": ("आंशिक सहमति", "Models partially agree"),
            "disagree": ("मॉडलों में असहमति", "Models disagree"),
        }
        ag = agree_map.get(prediction.get("agreement_status", ""), ("अज्ञात", "Unknown"))[idx]
        pdf.ln(2)
        pdf.use_body_font(size=9, force_en=True)
        pdf.multi_cell(
            180,
            5,
            f"Random Forest output: {rf.get('top_label', 'N/A')}  |  "
            f"Decision Tree output: {dt.get('top_label', 'N/A')}  |  {ag if lang == 'en' else prediction.get('agreement_status', '')}",
        )
        pdf.use_body_font(size=8)
        pdf.set_text_color(79, 99, 96)
        pdf.multi_cell(180, 4.8, prediction.get("uncertainty_note_hi" if lang == "hi" else "uncertainty_note_en", ""))
        pdf.set_text_color(20, 36, 33)
        pdf.ln(4)

    # Caution notes
    cautions = safety.get("caution_notes") or []
    if cautions and not safety.get("emergency_triggered"):
        pdf.use_body_font(bold=True, size=10)
        pdf.set_text_color(146, 64, 14)
        pdf.cell(0, 6, "ध्यान देने योग्य सावधानियां" if lang == "hi" else "Caution Notes", new_x="LMARGIN", new_y="NEXT")
        pdf.use_body_font(size=9)
        for c in cautions:
            pdf.multi_cell(180, 5, f"• {c['label_hi' if lang == 'hi' else 'label_en']}")
        pdf.set_text_color(20, 36, 33)
        pdf.ln(3)

    # Specialist recommendation
    spec = assessment.get("specialist")
    if spec and not safety.get("emergency_triggered"):
        pdf.use_body_font(bold=True, size=11)
        pdf.cell(0, 7, "3. सुझाये गए विशेषज्ञ" if lang == "hi" else "3. Suggested Specialist Category", new_x="LMARGIN", new_y="NEXT")
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(2)
        pdf.use_body_font(bold=True, size=10)
        pdf.multi_cell(180, 6, spec.get("specialist_hi" if lang == "hi" else "specialist_en", ""))
        pdf.use_body_font(size=9)
        pdf.multi_cell(180, 5.2, spec.get("rationale_hi" if lang == "hi" else "rationale_en", ""))
        pdf.multi_cell(180, 5.2, spec.get("primary_care_note_hi" if lang == "hi" else "primary_care_note_en", ""))
        pdf.ln(3)

        # Low-risk home care guidance
        home_care = spec.get("home_care_hi" if lang == "hi" else "home_care_en") or []
        if home_care:
            pdf.use_body_font(bold=True, size=10)
            pdf.cell(0, 6, "सामान्य देखभाल जानकारी (कोई दवा निर्देश नहीं)" if lang == "hi" else "General Home-Care Guidance (No Medication Instructions)", new_x="LMARGIN", new_y="NEXT")
            pdf.use_body_font(size=9)
            for tip in home_care:
                pdf.multi_cell(180, 5, f"• {tip}")
            pdf.ln(3)

    # Version Metadata Footer Section
    pdf.set_draw_color(214, 228, 223)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(2)
    pdf.set_text_color(79, 99, 96)
    pdf.use_body_font(size=8, force_en=True)
    pdf.multi_cell(
        180,
        4.5,
        f"Traceability  |  Model: {versions.get('model_version', 'N/A')}  |  "
        f"Dataset: {versions.get('dataset_version', 'N/A')}  |  "
        f"Safety Rules: {versions.get('safety_rule_version', 'N/A')}  |  "
        f"Mapping: {versions.get('mapping_version', 'N/A')}\n"
        f"No personal identifiers are stored in this generated PDF.",
    )

    return bytes(pdf.output())
