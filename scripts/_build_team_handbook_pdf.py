"""One-off generator for the teammate handbook PDF. Not part of the runtime app."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "SkyGuard_AI_Team_Handbook.pdf"
LOGO = ROOT / "frontend" / "public" / "skyguard-logo.png"

NAVY = colors.HexColor("#0F2744")
TEAL = colors.HexColor("#1F6B8A")
PALE = colors.HexColor("#F3F6F9")
LINE = colors.HexColor("#C5D0DA")
INK = colors.HexColor("#1C2430")
MUTED = colors.HexColor("#4A5563")
CODE_BG = colors.HexColor("#EEF2F6")


def styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "cover_kicker": ParagraphStyle(
            "cover_kicker",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=TEAL,
            alignment=TA_CENTER,
            letterSpacing=1.2,
            spaceAfter=8,
        ),
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=34,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=10,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=12,
            leading=17,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=NAVY,
            spaceBefore=16,
            spaceAfter=8,
            borderPadding=0,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=TEAL,
            spaceBefore=12,
            spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "h3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=INK,
            alignment=TA_JUSTIFY,
            spaceAfter=7,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=13.5,
            textColor=INK,
            leftIndent=4,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=MUTED,
            spaceAfter=4,
        ),
        "cell": ParagraphStyle(
            "cell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=11,
            textColor=INK,
        ),
        "cell_h": ParagraphStyle(
            "cell_h",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.2,
            leading=11,
            textColor=colors.white,
        ),
        "code": ParagraphStyle(
            "code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=8,
            leading=11,
            textColor=INK,
            backColor=CODE_BG,
            leftIndent=6,
            rightIndent=6,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "toc": ParagraphStyle(
            "toc",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=16,
            textColor=INK,
        ),
        "callout": ParagraphStyle(
            "callout",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=NAVY,
            backColor=PALE,
            borderPadding=6,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "slide_h": ParagraphStyle(
            "slide_h",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=colors.white,
            spaceAfter=4,
        ),
        "slide_b": ParagraphStyle(
            "slide_b",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=12.5,
            textColor=INK,
            leftIndent=2,
            spaceAfter=1,
        ),
        "slide_say": ParagraphStyle(
            "slide_say",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=8.4,
            leading=11.5,
            textColor=TEAL,
            spaceBefore=4,
        ),
    }


def bullets(items: list[str], s: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, s["bullet"]), leftIndent=12) for item in items],
        bulletType="bullet",
        start="•",
        leftIndent=16,
        spaceBefore=2,
        spaceAfter=8,
        bulletFontName="Helvetica",
        bulletFontSize=9,
    )


def table(headers: list[str], rows: list[list[str]], s: dict[str, ParagraphStyle], col_widths=None):
    data = [[Paragraph(h, s["cell_h"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(c, s["cell"]) for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
                ("GRID", (0, 0), (-1, -1), 0.3, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return t


def code_block(text: str, s: dict[str, ParagraphStyle]) -> Preformatted:
    return Preformatted(text.strip("\n"), s["code"])


def slide_card(num: int, title: str, points: list[str], speak: str, s: dict[str, ParagraphStyle]):
    """One boxed unit = one PPT slide you can copy."""
    head = Table(
        [[Paragraph(f"SLIDE {num}  ·  {title}", s["slide_h"])]],
        colWidths=[174 * mm],
    )
    head.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    body_bits = [Paragraph(f"• {p}", s["slide_b"]) for p in points]
    body_bits.append(Paragraph(f"<b>Speak:</b> {speak}", s["slide_say"]))
    body = Table([[body_bits]], colWidths=[174 * mm])
    body.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.6, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    wrap = Table([[head], [body]], colWidths=[174 * mm])
    wrap.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return wrap


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, A4[1] - 12 * mm, A4[0], 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(18 * mm, A4[1] - 7.5 * mm, "SkyGuard AI  ·  SIH 2026 PS 26073  ·  Team handbook")
    canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 7.5 * mm, "Internal — teammates and viva")
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, A4[0], 10 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(18 * mm, 4 * mm, "github.com/mohitt38/SkyGuard-AI")
    canvas.drawRightString(A4[0] - 18 * mm, 4 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], 28 * mm, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.rect(0, 28 * mm, A4[0], 2.2 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 9)
    canvas.drawCentredString(A4[0] / 2, 16 * mm, "Updated handbook  ·  Public Vercel site + ops UI + mobile + v0.1.0 MVP")
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(A4[0] / 2, 10 * mm, "Give teammates this PDF, then the GitHub repo for the running code")
    canvas.restoreState()


def build() -> None:
    s = styles()
    story: list = []

    story.append(Spacer(1, 10 * mm))
    if LOGO.exists():
        mark = Image(str(LOGO), width=48 * mm, height=48 * mm)
        mark.hAlign = "CENTER"
        story.append(mark)
        story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("TEAM HANDBOOK + PPT SOURCE  ·  HINGLISH END-TO-END + ENGLISH REFERENCE", s["cover_kicker"]))
    story.append(Paragraph("SkyGuard AI", s["cover_title"]))
    story.append(
        Paragraph(
            "AI/ML-Based Intelligent Anomaly Detection<br/>for Automatic Weather Stations (AWS)",
            s["cover_sub"],
        )
    )
    story.append(Spacer(1, 8 * mm))
    story.append(
        Paragraph(
            "Smart India Hackathon 2026  ·  Problem Statement 26073<br/>"
            "Ministry of Earth Sciences (MoES)  ·  India Meteorological Department<br/>"
            "Category: Software  ·  Theme: Disaster Management",
            s["cover_sub"],
        )
    )
    story.append(Spacer(1, 10 * mm))
    story.append(
        table(
            ["Team", "Role"],
            [
                ["Mohit", "AI/ML, detection, ensemble, APIs, backend"],
                ["Vandita", "Dashboard, charts, UX, WebSocket UI"],
                ["Sakina", "Data, injection, evaluation, tests, docs"],
            ],
            s,
            col_widths=[50 * mm, 80 * mm],
        )
    )
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("Repository: https://github.com/mohitt38/SkyGuard-AI", s["cover_sub"]))
    story.append(Paragraph("Local folder: D:\\Office\\College", s["cover_sub"]))
    story.append(Paragraph("If any later note conflicts with docs/CONTEXT.md, CONTEXT.md wins.", s["small"]))
    story.append(PageBreak())

    story.append(Paragraph("How to use this file", s["h1"]))
    story.append(
        Paragraph(
            "Pehle <b>H. Hinglish end-to-end</b> padho — project kya hai, demo mein kya dekhna, kya bolna, "
            "kyun bolna, aur logic. Part A English story hai. Part B PPT slides hain. Baaki chapters "
            "technical reference hain. Judge ke saamne English bolo; seekhne ke liye Hinglish use karo.",
            s["body"],
        )
    )
    story.append(Paragraph("Contents", s["h1"]))
    toc = [
        "H. Hinglish end-to-end — kya hai, kya dikhana, kya bolna, kyun, logic",
        "A. What the project is about (the story)",
        "B. Ready-to-copy PPT — 20 slides",
        "1. What this project is (and is not)",
        "2. Official SIH problem we are answering",
        "3. What we actually built (MVP + later updates)",
        "4. How the system works end to end",
        "5. Anomaly types the software can report",
        "6. Detectors, ensemble, confidence, explanations",
        "7. Corrections and sensor health",
        "8. Data: synthetic generation and injection",
        "9. Tech stack (every layer)",
        "10. Repository map",
        "11. Start from zero — full Windows setup",
        "12. Daily commands (train, evaluate, test, demo)",
        "13. Dashboard pages and how to demo",
        "14. API and WebSocket",
        "15. Measured evaluation (do not invent numbers)",
        "16. Git workflow after the first push",
        "17. Team roles and viva talking points",
        "18. Language rules, limitations, troubleshooting",
        "19. Viva question bank (copy answers)",
        "21. Plan to improve accuracy (roadmap — not done yet)",
        "22. How to put the website live (free platforms)",
        "23. Where to read more",
        "24. Live city weather (OpenWeather + location)",
        "25. Dashboard brand and layout (logo, light UI)",
        "26. What changed for the public site (Vercel, mobile, showcase)",
    ]
    for item in toc:
        story.append(Paragraph(item, s["toc"]))
    story.append(PageBreak())

    # ----- HINGLISH END-TO-END -----
    story.append(Paragraph("H. Hinglish end-to-end (Vandita / Sakina / Mohit)", s["h1"]))
    story.append(
        Paragraph(
            "Yeh chapter poori project ek jagah pe hai. Screen pe SIH / PS number mat likho. "
            "Woh sirf viva speech aur is handbook mein hai.",
            s["body"],
        )
    )

    story.append(Paragraph("H.1 Project ek line mein", s["h2"]))
    story.append(
        Paragraph(
            "<b>SkyGuard AI weather forecast nahi hai.</b> Yeh software Automatic Weather Station "
            "(AWS) ke <b>teen numbers</b> dekhta hai — temperature (°C), pressure (hPa), humidity (%) — "
            "aur bolta hai: yeh reading normal lagti hai ya faulty / inconsistent. "
            "Doctor weather ka nahi, <b>sensor-data ka doctor</b> hai.",
            s["body"],
        )
    )

    story.append(Paragraph("H.2 30 second — muh pe yaad karo", s["h2"]))
    story.append(
        Paragraph(
            "Automatic Weather Stations galti se spike, freeze, missing packet, ya aapas mein inconsistent "
            "T/P/RH bhej sakti hain. SkyGuard AI har observation ko rules, robust statistics, dew-point "
            "check, joint T/P/RH check, aur Isolation Forest se dekhta hai. Phir probable type, severity, "
            "0–100 confidence (probability nahi), evidence, optional estimate, aur health score dikhata hai. "
            "Demo synthetic / public city weather pe hai — official IMD live feed claim nahi.",
            s["callout"],
        )
    )

    story.append(Paragraph("H.3 Yeh kya NAHI hai (clear bolo, warna judge confuse)", s["h2"]))
    story.append(
        bullets(
            [
                "Weather forecast / rain / flood / cyclone prediction nahi.",
                "Official IMD production system nahi. Ministry ka live AWS socket nahi mila.",
                "ESP32 / roof sensor connected nahi. Hardware future hai.",
                "Root cause “sensor burned” confirm nahi karta — probable data fault batata hai.",
                "Confidence score calibrated probability nahi hai.",
                "Dashboard pe SIH 2026 / PS 26073 / “IMD official” text nahi hai — product UI hai.",
            ],
            s,
        )
    )
    story.append(
        Paragraph(
            "<b>Kyun yeh list pehle?</b> Agar tum “we detect disasters” bol doge, project galat category "
            "lagta hai. PS Disaster Management theme pe hai kyunki galat AWS data se alerts kharab ho "
            "sakte hain — hamara kaam data trust hai, disaster model nahi.",
            s["body"],
        )
    )

    story.append(Paragraph("H.4 Problem kyun hai", s["h2"]))
    story.append(
        Paragraph(
            "AWS akela khada station hai. Number galat aaya to models aur operators use truth maan lete hain. "
            "Official example: ek station 55°C + extreme humidity + odd pressure, neighbours normal — "
            "heatwave mat ghoosao, <b>probable sensor anomaly</b> treat karo. 55°C universal law nahi, "
            "example hai. Isliye hamare thresholds config mein hain.",
            s["body"],
        )
    )

    story.append(Paragraph("H.5 Official PS se kya liya, kya nahi banaya", s["h2"]))
    story.append(
        table(
            ["PS maangta hai", "Hamne kya kiya", "Kyun / limit"],
            [
                ["Real-time anomaly alerts", "Har row detect() se; WebSocket + Live page", "Laptop replay / city API. IMD socket nahi."],
                ["Type, severity, confidence", "Sudden jump, stuck, missing… + Mild/Watch/Serious/Urgent + 0–100", "Type probable hai, hardware confirm nahi."],
                ["Dashboard + health", "Home / Live / Alerts / Health / Scores / How it works", "Health analytical hai, failure date nahi."],
                ["Optional correction", "Suggested T/P/RH, raw overwrite nahi", "Estimate label. Truth replace nahi."],
                ["Historical / simulated / streaming", "Synthetic CSV + replay + OpenWeather city", "City weather already clean — alert kam."],
                ["SHAP / ESP32 suggested", "SHAP optional; ESP32 nahi", "ESP32 suggested tech, mandatory nahi."],
            ],
            s,
            col_widths=[42 * mm, 66 * mm, 66 * mm],
        )
    )

    story.append(Paragraph("H.6 Data teen tarah ka — label hamesha bolo", s["h2"]))
    story.append(
        table(
            ["Source", "Screen pe kya dikhega", "Kab use", "Kya mat bolo"],
            [
                ["Get city weather", "City weather · LIVE_UDAIPUR type", "Healthy feed dikhana", "Yeh IMD AWS hai"],
                ["Show sample fault", "Sample fault · DEMO_FAULT 55.4°C / 978 / 97", "Alert walkthrough", "Yeh live Udaipur heatwave hai"],
                ["Play saved series", "Replay · labelled synthetic file", "Stuck / missing / jump variety", "Yeh real station dump hai"],
            ],
            s,
            col_widths=[36 * mm, 50 * mm, 44 * mm, 44 * mm],
        )
    )
    story.append(
        Paragraph(
            "Sample CSVs <font face='Courier'>data/sample/</font> synthetic hain, seed 42. "
            "Sakina yeh generate + inject karti hai. Official IMD file repo mein nahi hai.",
            s["body"],
        )
    )

    story.append(Paragraph("H.7 Logic end-to-end (pipeline)", s["h2"]))
    story.append(
        Paragraph(
            "Ek hi rasta: CSV / Live API / sample fault → validate teen fields → "
            "<b>detect()</b> (rules + stats + physical + joint + Isolation Forest) → ensemble → "
            "SQLite + WebSocket → React UI. Frontend apna detector nahi likhta. "
            "Isliye API, replay, evaluation same logic use karte hain.",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Input: timestamp, station_id, temperature_c, pressure_hpa, humidity_pct.",
                "Har layer score + flags nikalta hai.",
                "Ensemble weights jodta hai (design choice, “optimal” mat bolo).",
                "Threshold se upar = anomaly. Type priority se choose (specific pehle).",
                "Raw row database mein jaisi-ki-taisi. Suggested values alag columns.",
                "Health us station ke recent missing/anomaly/frozen/spike rates se.",
            ],
            s,
        )
    )

    story.append(Paragraph("H.8 Paanch detectors — kya / kyun", s["h2"]))
    story.append(
        table(
            ["Layer", "Simple logic", "Kyun rakha"],
            [
                ["Rules", "Missing, RH 0–100, jump, stuck window, sanity envelope", "Model file na ho tab bhi demo chale."],
                ["Statistical", "Rolling median + MAD robust z-score (causal window)", "Climate Gaussian assume nahi; local outlier."],
                ["Physical", "Dew-point air temp se upar nahi hona chahiye (Magnus / Alduchov–Eskridge 1996)", "T aur RH aapas mein physical sense."],
                ["Joint T/P/RH", "Teen variables saath unusual combination", "Ek-ek theek, teeno milke galat."],
                ["Isolation Forest", "Rare point kam random splits mein isolate (Liu et al. 2008)", "Unsupervised pattern; deep learning nahi kyunki 3 columns, explain + demo heavy."],
            ],
            s,
            col_widths=[36 * mm, 72 * mm, 66 * mm],
        )
    )
    story.append(
        Paragraph(
            "Isolation Forest train clean earlier time pe — shuffle nahi (leakage). "
            "Vercel pe model aksar loaded nahi. Bolo: rules still run.",
            s["body"],
        )
    )

    story.append(Paragraph("H.9 Confidence, explanation, estimate, health", s["h2"]))
    story.append(
        bullets(
            [
                "Confidence = 100 × clip(weighted score, 0, 1). Probability mat bolo.",
                "Explanation: kaunsi layer, kitna deviation. SHAP milta hai to IF ke liye; warna median-deviation rank. LLM se story invent nahi.",
                "Suggested value interpolate / median — estimated. Raw 55.4 overwrite nahi.",
                "Health 0–100 analytical trend, maintenance date nahi.",
                "Severity screen pe: Mild / Watch / Serious / Urgent (andar LOW/MEDIUM/HIGH/CRITICAL).",
            ],
            s,
        )
    )

    story.append(Paragraph("H.10 Screen map — kya dekho", s["h2"]))
    story.append(
        table(
            ["Tab", "Kya dikhana", "Kyun yeh tab"],
            [
                ["Home", "Latest T/P/RH, last alert, health snapshot, chart empty/filled", "Pehla impression: ops desk, teen variables."],
                ["Live", "City box + Get city weather / Show sample fault / Play saved series / Stop", "Yahan se data aata hai. Demo ka heart."],
                ["Alerts", "Table + row click = evidence", "Judge ko list + detail dono."],
                ["Health", "Score + Update button", "PS “sensor health” tick. Hardware diagnosis nahi."],
                ["Scores", "evaluate.py numbers ya empty", "Accuracy tab hi jab file exist kare."],
                ["How it works", "Saat layers, limits", "Architecture bina jargon ke."],
            ],
            s,
            col_widths=[32 * mm, 78 * mm, 64 * mm],
        )
    )
    story.append(
        Paragraph(
            "Header: original logo + SkyGuard AI (Sora), UTC clock, Online/Offline. "
            "Public site: https://skyguardai-live.vercel.app  ·  Local: UI 5173, API 8001.",
            s["body"],
        )
    )

    story.append(Paragraph("H.11 Live demo — har step: dekho / bolo / kyun", s["h2"]))
    story.append(
        table(
            ["Step", "Kya dekho", "Kya bolo (English judge ke liye)", "Kyun"],
            [
                ["1. URL kholo", "Home, sky, logo, tabs, Online", "SkyGuard AI watches T, P and RH for data faults — it does not forecast weather.", "Scope lock. Galat expectation hatana."],
                ["2. Optional: Get city weather", "Udaipur (ya city), flat chart, no alert", "This is a public city API, not an IMD Automatic Weather Station. A quiet chart is healthy weather.", "Live path dikhana + honesty."],
                ["3. Show sample fault", "DEMO_FAULT, 55.4 / 978 / 97, Alert raised", "This is a demonstration row, not city weather. The official PS used a similar 55°C example.", "Alert guarantee. City feed aksar clean."],
                ["4. Alert raised", "Sudden jump, Serious/Urgent, score /100", "Type, how serious, and a 0–100 confidence score — not a probability.", "PS expected outputs screen pe."],
                ["5. Evidence card", "Which checks fired, suggested estimate, raw same", "Raw data is never overwritten. The estimate is optional.", "Explainability + no silent correction."],
                ["6. Alerts tab", "Row, Apply, All stations", "The explorer lists the same events the detector stored.", "Ek detect() UI + API dono."],
                ["7. Health", "Score, Update", "This is an analytical health score, not a hardware self-test or a failure date.", "Overclaim rokna."],
                ["8. How it works / close", "Layers list", "Rules still run if Isolation Forest is not loaded. No ESP32. Synthetic or public weather only.", "Limits pehle tum bolo, judge se pehle."],
            ],
            s,
            col_widths=[28 * mm, 42 * mm, 56 * mm, 48 * mm],
        )
    )
    story.append(
        Paragraph(
            "<b>Variety chahiye?</b> Live → Play saved series. Banner “Simulated Real-Time Stream” "
            "point karo. Stop se replay rukta hai. Isolation Forest / Scores sirf tab kholo jab numbers "
            "is host pe measure hue hon — invent mat karo.",
            s["body"],
        )
    )

    story.append(Paragraph("H.12 Presentation order (PPT + viva)", s["h2"]))
    story.append(
        bullets(
            [
                "Slide 1: SkyGuard AI — sensor-data doctor, not a forecast. Team: Mohit, Vandita, Sakina.",
                "Slide 2: Problem — spike, stuck, missing, inconsistent T/P/RH. PS example 55°C.",
                "Slide 3: Scope — teen variables. Non-scope — forecast, IMD production, ESP32.",
                "Slide 4: Architecture box — ingest → 5 layers → ensemble → SQLite/WS → UI.",
                "Slide 5: Live screenshot sirf real run se (Home + Alert raised).",
                "Slide 6: Evaluation numbers sirf evaluate.py file se. Nahi to “not measured on this host”.",
                "Slide 7: Limitations + future (neighbours, ESP32, real IMD dump).",
                "Live demo H.11 ke order mein. Video of fake IMD control room mat chalana.",
            ],
            s,
        )
    )

    story.append(Paragraph("H.13 Kaun kya explain kare", s["h2"]))
    story.append(
        table(
            ["Kaun", "Viva mein yeh pakka bolo", "Mat ulajhna"],
            [
                ["Mohit", "5 layers, Isolation Forest (rare = jaldi isolate), ensemble weights design choice, confidence ≠ probability, temporal split no leakage, why not deep learning", "“98% accurate” / “we know the hardware failed”"],
                ["Vandita", "Tab map, Alert raised, city vs sample vs replay labels, filters, empty states, logo/light UI, Vercel same-origin", "Black theme / SIH text screen pe"],
                ["Sakina", "Synthetic generator + injector labels, metrics (precision/recall/F1/FAR), tests, koi IMD dump nahi", "Unmeasured score paste"],
                ["Sab", "PS 26073 ek minute, limitations list, “no hardware root cause”", "ESP32 built, official live IMD"],
            ],
            s,
            col_widths=[28 * mm, 90 * mm, 56 * mm],
        )
    )

    story.append(Paragraph("H.14 Common viva — short Hinglish answers", s["h2"]))
    story.append(
        table(
            ["Sawal", "Jawabi line"],
            [
                ["Anomaly detection kya hai?", "Pattern se hatke observation dhundhna. Yahan faulty / inconsistent AWS T/P/RH."],
                ["Kyun Isolation Forest?", "3-column unsupervised, tez, 2008 baseline, explainable enough. Rules + stats saath."],
                ["Kyun deep learning nahi?", "Teen variables ke liye heavy + overfit synthetic pe + explain mushkil. Later comparison ho sakta hai."],
                ["Frozen kya?", "Same number N steps tak. Stuck report ho sakta hai. Cause confirm nahi."],
                ["Asli weather vs fault?", "Perfect nahi. Genuine extreme bhi anomaly lag sakta hai. Neighbours future. Evidence, certainty nahi."],
                ["Labels kaise?", "Injector likhta hai kya inject kiya. Human-labelled IMD storms nahi."],
                ["Confidence = probability?", "Nahi. Ensemble score. Calibrate nahi kiya."],
                ["ESP32 kahan?", "PS suggested tech. MVP software detection + dashboard. Hardware nahi tha, block nahi kiya."],
                ["Accuracy 98%?", "Nahi bolte. Evaluation JSON padho ya “not measured on this machine”."],
                ["IMD data?", "Is repo mein official IMD file nahi, jab tak CONTEXT.md update na ho."],
            ],
            s,
            col_widths=[48 * mm, 126 * mm],
        )
    )

    story.append(Paragraph("H.15 Honesty checklist (demo se pehle tick)", s["h2"]))
    story.append(
        bullets(
            [
                "Replay pe “Simulated Real-Time Stream” dikh raha hai.",
                "Sample ko synthetic / demonstration bola.",
                "Koi invented % nahi.",
                "“Hardware confirmed” nahi.",
                "ESP32 built imply nahi.",
                "Suggested values pe estimated.",
                "City weather ko IMD AWS nahi bola.",
                "Vercel pe Isolation Forest missing ho to wahi bola.",
            ],
            s,
        )
    )
    story.append(
        Paragraph(
            "Agar kuch unknown hai: “Not provided in the supplied SIH problem statement” ya "
            "“Not yet measured.” Guess se gap mat bharo.",
            s["callout"],
        )
    )
    story.append(PageBreak())

    # ----- PART A: STORY -----
    story.append(Paragraph("A. What the project is about (the story)", s["h1"]))
    story.append(Paragraph("A.1 The world around the problem", s["h2"]))
    story.append(
        Paragraph(
            "India’s weather and disaster-monitoring services depend on Automatic Weather Stations (AWS). "
            "An AWS is a small unattended station that repeatedly measures the atmosphere and sends those "
            "numbers to a network. Operators, models, and alerts treat those numbers as truth. If the "
            "numbers are wrong, the next decision can be wrong too.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "The official problem owner is the Ministry of Earth Sciences / India Meteorological Department, "
            "through Smart India Hackathon 2026, Problem Statement <b>26073</b>. Theme: Disaster Management. "
            "Category: Software. The official title is: <i>AI/ML-Based Intelligent Anomaly Detection for "
            "Automatic Weather Stations (AWS)</i>.",
            s["body"],
        )
    )
    story.append(Paragraph("A.2 What goes wrong on a station", s["h2"]))
    story.append(
        Paragraph(
            "Real sensors and links fail in boring, dangerous ways. A temperature channel can jump to an "
            "impossible spike. A value can freeze and repeat for hours (stuck report). A packet can drop, "
            "so temperature, pressure, or humidity arrives empty. Humidity can be reported as 140%. Two or "
            "three variables can jump together in a way that does not look like weather, it looks like a "
            "bad observation. The official PS example: a station suddenly near 55°C with extreme humidity "
            "and odd pressure while neighbours stay normal — treat that as a <b>probable sensor anomaly</b>, "
            "not automatically as a heatwave.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "Those example numbers are <b>illustrative</b>. We do not treat 55°C as a universal physical law. "
            "We use configurable sanity envelopes and evidence.",
            s["body"],
        )
    )
    story.append(Paragraph("A.3 What SkyGuard AI is in one sentence", s["h2"]))
    story.append(
        Paragraph(
            "<b>SkyGuard AI is explainable software that flags faulty or inconsistent Automatic Weather "
            "Station readings of temperature, pressure, and humidity — it is not a weather forecast.</b>",
            s["callout"],
        )
    )
    story.append(
        Paragraph(
            "A useful metaphor for slides: <b>a doctor for weather-station data</b>. The patient is the "
            "observation (T, P, RH). The diagnosis is a probable anomaly category plus evidence. The "
            "prescription is “inspect / estimate,” not “the hardware is destroyed.” We never treat the "
            "dashboard as an official IMD live feed.",
            s["body"],
        )
    )
    story.append(Paragraph("A.4 What we watch (only three variables)", s["h2"]))
    story.append(
        Paragraph(
            "The MVP is deliberately narrow so the science stays honest. We watch only:",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Temperature (°C) — air temperature reported by the station.",
                "Atmospheric pressure (hPa) — station pressure in hectopascals.",
                "Relative humidity (%) — must live in 0–100 if it is really RH%.",
                "Plus station_id and timestamp. Demo IDs AWS_001 / AWS_002 are synthetic, not official IMD IDs.",
            ],
            s,
        )
    )
    story.append(
        Paragraph(
            "We do <b>not</b> ingest rainfall, wind, solar radiation, radar, satellite, or flood models. "
            "Those are different problems. Adding them would change the official three-parameter scope.",
            s["body"],
        )
    )
    story.append(Paragraph("A.5 What the software does for each row", s["h2"]))
    story.append(
        Paragraph(
            "Every incoming observation is validated and stored raw. Then five checks run: rules "
            "(missing, frozen, jumps, envelopes), robust statistics (rolling median + MAD z-score), "
            "physical consistency (RH domain + published dew-point formula), joint T/P/RH consistency "
            "(two or more variables unusual together), and Isolation Forest (unsupervised ML on features "
            "built only from T, P, RH, and time). An ensemble decides whether to raise an alert. If yes, "
            "the UI shows probable type, severity, Anomaly Confidence Score 0–100, a reason with real "
            "measured numbers, optional estimated T/P/RH, and an analytical sensor-health score.",
            s["body"],
        )
    )
    story.append(Paragraph("A.6 Why this is a disaster-management software project", s["h2"]))
    story.append(
        Paragraph(
            "We are not predicting a cyclone. We are protecting the <b>data quality</b> that disaster "
            "and weather services rely on. Bad AWS data can look like an extreme event. Flagging it "
            "early, with an explanation, is the SIH outcome: alerts, classification, confidence, "
            "dashboard, health, optional correction. Hardware (ESP32) is only a suggested technology "
            "in the PS. Our MVP is software on a laptop.",
            s["body"],
        )
    )
    story.append(Paragraph("A.7 What “real-time” means in our demo", s["h2"]))
    story.append(
        Paragraph(
            "The official PS asks for real-time streams. No live IMD socket was provided. We replay a "
            "labelled synthetic CSV over a WebSocket, one row at a time, through the <b>same</b> detect "
            "function as a live POST. The banner must say <b>Simulated Real-Time Stream</b>. That is an "
            "honest demo of streaming behaviour, not a fake live IMD feed.",
            s["body"],
        )
    )
    story.append(Paragraph("A.8 What success looks like for SIH / FYP", s["h2"]))
    story.append(
        bullets(
            [
                "A judge can understand the problem in 30 seconds (doctor for sensor data).",
                "A teammate can clone the repo and run the dashboard the same day.",
                "An alert shows evidence (actual Δ°C, robust z, dew-point gap) — not generic text.",
                "Metrics on the Evaluation page come from a real evaluate.py run, or the page is empty.",
                "Limitations are spoken out loud: synthetic data, no hardware claim, confidence ≠ probability.",
            ],
            s,
        )
    )
    story.append(Paragraph("A.9 30-second pitch (memorize)", s["h2"]))
    story.append(
        Paragraph(
            "Automatic Weather Stations can spike, freeze, drop packets, or report internally inconsistent "
            "values. For SIH 2026 problem 26073 we built SkyGuard AI: a local system that checks each "
            "observation with rules, robust statistics, a published dew-point check, joint T/P/RH "
            "consistency, and Isolation Forest. It shows a probable type, severity, a 0–100 Anomaly "
            "Confidence Score, the evidence, optional estimated values, and a sensor-health trend. We "
            "demo it on reproducible synthetic streams labelled as synthetic — we are not claiming an "
            "official IMD live feed.",
            s["callout"],
        )
    )
    story.append(Paragraph("A.10 1-minute pitch (add this after the 30-second)", s["h2"]))
    story.append(
        Paragraph(
            "The official problem allows historical, simulated, or streaming data and lists expected "
            "outputs: alerts, severity, confidence, classification, dashboard, health, optional correction. "
            "ESP32 is suggested, not our MVP dependency. If the Isolation Forest file is missing, rules "
            "still run. Raw data is never overwritten. Confidence is an ensemble score, not a calibrated "
            "probability. We evaluate on labelled injected anomalies and only quote numbers from that run.",
            s["body"],
        )
    )
    story.append(PageBreak())

    # ----- PART B: PPT SLIDES -----
    story.append(Paragraph("B. Ready-to-copy PPT — 20 slides", s["h1"]))
    story.append(
        Paragraph(
            "Open PowerPoint. Create 20 slides. Copy each box’s title and bullets. The grey-green "
            "<i>Speak</i> line is what you say — do not paste it on the slide if it feels long; keep it "
            "in presenter notes. Use a simple dark-navy title bar. Do not add fake accuracy percentages "
            "or screenshots you did not capture from a real run.",
            s["body"],
        )
    )
    story.append(Spacer(1, 2 * mm))
    slides = [
        (
            1,
            "Title",
            [
                "SkyGuard AI",
                "AI/ML Anomaly Detection for Automatic Weather Stations",
                "SIH 2026  ·  PS 26073  ·  MoES / IMD  ·  Software  ·  Disaster Management",
                "Team: Mohit, Vandita, Sakina",
                "v0.1.0 Functional MVP  ·  github.com/mohitt38/SkyGuard-AI",
            ],
            "State the official title and that this is software, not a hardware booth.",
        ),
        (
            2,
            "The problem in one picture",
            [
                "AWS stations send T, P, RH used for monitoring and disaster-related services",
                "Faults: spikes, frozen/stuck values, missing packets, impossible RH, joint inconsistency",
                "Official example: sudden ~55°C + extreme humidity + odd pressure vs neighbours",
                "Bad data can look like a real extreme event",
            ],
            "Pause on “doctor for sensor data.” 55°C is an example, not our universal law.",
        ),
        (
            3,
            "What SkyGuard AI is",
            [
                "Explainable software that flags faulty or inconsistent AWS readings",
                "Only three parameters: temperature °C, pressure hPa, relative humidity %",
                "Outputs: alert, probable type, severity, Anomaly Confidence Score 0–100, evidence",
                "Also: optional estimated value, analytical sensor-health score, dashboard",
                "Not a forecast. Not a flood model. Not an official IMD production system.",
            ],
            "Repeat the one-line pitch. Point at “not a forecast” so nobody misunderstands.",
        ),
        (
            4,
            "Official ask vs our MVP",
            [
                "Official: real-time alerts, classification, confidence, XAI, health, optional correction",
                "Official allows: historical / simulated / streaming data",
                "We built: local FastAPI + React, synthetic labelled stream, five detectors",
                "Suggested ESP32 / Edge AI: documented future, not blocking the MVP",
                "No official IMD API or dataset was supplied — we do not invent one",
            ],
            "This slide answers “why no live IMD feed / why no ESP32.”",
        ),
        (
            5,
            "Scope and non-scope",
            [
                "In: ingest, validate, detect, explain, estimate, health, replay, evaluate, tests, docs",
                "Out: rainfall, wind, radar, satellite, NWP, chatbot, login, cloud, Kubernetes",
                "Out: claiming hardware root cause or production IMD accuracy",
                "Future: real verified dataset, neighbour stations, calibration, ESP32, extra models",
            ],
            "Judges like a clean scope. Say what you refused to fake.",
        ),
        (
            6,
            "Architecture",
            [
                "CSV / REST / replay → Pydantic validate → store RAW row in SQLite",
                "Then: rules + robust stats + physical + joint T/P/RH + Isolation Forest",
                "Ensemble → type / severity / confidence / explanation / optional estimate",
                "REST + WebSocket → React dashboard (6 pages)",
                "One detect() function for API, replay, and evaluation",
            ],
            "Draw this as boxes left-to-right. Say “layered monolith on a laptop.”",
        ),
        (
            7,
            "Five detectors",
            [
                "Rules: missing, frozen window, jumps, configurable T/P envelopes, RH domain",
                "Statistics: causal rolling median + MAD robust z-score",
                "Physical: RH in 0–100; dew point ≤ T (Magnus / Alduchov–Eskridge 1996)",
                "Joint multivariate: 2+ of T/P/RH unusual together",
                "ML: Isolation Forest on features from T, P, RH, time only",
            ],
            "If the model file is missing, the first four still work. That is intentional.",
        ),
        (
            8,
            "How we decide an alert",
            [
                "combined = 0.30 rule + 0.25 stats + 0.30 ML + 0.15 physical",
                "Alert if combined ≥ 0.50, OR a specific layer fires, OR strong Isolation Forest",
                "Strong IF: sklearn predict = −1 AND mapped score ≥ 0.70",
                "Weak Isolation Forest alone is not enough (stops false-alarm spam)",
                "Weights are a design choice — we do not call them optimal",
            ],
            "This is decision D-017. Do not say “the AI is 90% sure.”",
        ),
        (
            9,
            "Anomaly types we report",
            [
                "SPIKE — sudden jump on one variable",
                "FROZEN_VALUE — same number for 6+ steps (default)",
                "COMMUNICATION_ERROR — missing T, P, or RH",
                "RANGE_VIOLATION — T/P outside demo sanity envelope",
                "PHYSICAL_INCONSISTENCY — RH outside 0–100 or dew point > T",
                "MULTIVARIATE_ANOMALY — two or more variables jointly unusual",
                "We say probable category, not “the board is burned”",
            ],
            "Walk two types with a hand gesture: jump vs stuck vs missing.",
        ),
        (
            10,
            "Explainability and confidence",
            [
                "Reasons use measured numbers: “Pressure changed by −21.90 hPa”",
                "SHAP when the optional library works; else rank deviations from train median",
                "UI label: Anomaly Confidence Score 0–100 — not a probability",
                "No LLM writes the explanation",
            ],
            "Open a real alert card if you have the demo running.",
        ),
        (
            11,
            "Correction and sensor health",
            [
                "Suggested value: interpolate if prev+next exist, else past-window median",
                "Humidity clipped to 0–100; no estimate if no history",
                "Raw observation is never overwritten in the database",
                "Health score 0–100 from missing / anomaly / frozen / spike rates",
                "Low score: “Possible sensor degradation — inspection recommended.”",
            ],
            "Show raw 55°C still stored, estimate shown separately.",
        ),
        (
            12,
            "Data strategy (be honest)",
            [
                "No official IMD file was provided or bundled",
                "Committed sample is synthetic, seed 42, 10-minute, 7 days, 2 demo stations",
                "Injector writes labels: spike, freeze, dropout, physical, multivariate",
                "Isolation Forest trains on clean earlier time — no row shuffle",
                "Never call this “real IMD AWS data”",
            ],
            "This slide protects you in viva. Say “simulated anomalies are allowed by the PS.”",
        ),
        (
            13,
            "Tech stack",
            [
                "Python 3.13 · FastAPI · Pydantic · SQLAlchemy / SQLite",
                "Pandas / NumPy / SciPy · scikit-learn Isolation Forest · optional SHAP",
                "React + TypeScript + Vite + Recharts + WebSocket",
                "pytest · Vitest · Ruff · config/skyguard.yaml",
                "No Docker / cloud / auth in the MVP",
            ],
            "One slide, no logo salad. Mention Isolation Forest paper year 2008 if asked.",
        ),
        (
            14,
            "Demo flow",
            [
                "Start backend :8001 and frontend :5173 (this repo’s Vite proxy uses 8001)",
                "How it works → three variables, synthetic",
                "Live → Play saved series → banner: Simulated Real-Time Stream",
                "Or Live → Show sample fault → Alert raised",
                "Alerts / Health / Scores (Scores only if evaluate.py was run)",
            ],
            "Do this live. Do not use a polished fake video of an IMD control room.",
        ),
        (
            15,
            "Measured results (synthetic injections only)",
            [
                "Run 2026-09-21, seed 42, model 20260921T084845Z",
                "Event-level recall 1.0 (50/50 events)",
                "Detectable-window precision 0.4674 · recall 1.0 · F1 0.637 · FAR 0.0519",
                "Multivariate type recall 1.0 on 4 joint rows (type F1 0.4706)",
                "These are not official IMD operational accuracy",
            ],
            "Read the numbers from the Evaluation page if it is open. Never invent a nicer %.",
        ),
        (
            16,
            "Limitations",
            [
                "Synthetic faults ≠ every real sensor failure",
                "No hardware, no neighbour-station check, no live IMD socket",
                "Genuine rare weather can look anomalous",
                "Confidence is not a calibrated probability",
                "Energy-efficiency SIH weight is not measured",
                "ESP32 not built",
            ],
            "Read this slide slowly. Honesty scores higher than a fake 98%.",
        ),
        (
            17,
            "Future work",
            [
                "Verified public or official AWS dataset (provenance checklist exists)",
                "Multi-station spatial consistency (official example mentions neighbours)",
                "Probability calibration; extra models (LOF, OCSVM) as comparison only",
                "ESP32 / edge prototype after the software story is solid",
                "Keep main stable; improve on feature branches",
            ],
            "Future work is labelled future. Do not imply it is already shipping.",
        ),
        (
            18,
            "Team and ask",
            [
                "Mohit — AI/ML, detectors, APIs",
                "Vandita — dashboard, charts, UX",
                "Sakina — data, evaluation, tests, docs",
                "Repo: github.com/mohitt38/SkyGuard-AI",
                "We are happy to walk the live demo and the Evaluation JSON",
            ],
            "End. Offer the laptop demo. Do not promise an IMD deployment.",
        ),
        (
            19,
            "How we will improve accuracy (plan)",
            [
                "Do not invent a nicer % — re-run evaluate.py after every change",
                "Optimize precision AND recall AND FAR AND event-level recall together",
                "Next: real/verified AWS data if license allows; neighbour stations; tune on validation",
                "Fix spike/multivariate type precision (snap-back rows, recovery jumps)",
                "Work on feature branches, keep main as v0.1.0 baseline",
            ],
            "This is a plan, not a claim that accuracy is already improved. See handbook §21.",
        ),
        (
            20,
            "How we can go live (free hosting)",
            [
                "Today: laptop demo at localhost:5173 + :8000",
                "Free path: Vercel/Netlify (frontend) + Render/Railway (backend API)",
                "Set VITE_API_BASE and CORS to the public API URL",
                "SQLite on free hosts is ephemeral — data can reset; no auth yet, so do not expose secrets",
                "A public URL is still synthetic demo, not an official IMD live feed",
            ],
            "Going live ≠ official IMD integration. See handbook §22 for exact steps.",
        ),
    ]
    for num, title, points, speak in slides:
        story.append(slide_card(num, title, points, speak, s))
        story.append(Spacer(1, 3.2 * mm))
    story.append(PageBreak())

    # 1
    story.append(Paragraph("1. What this project is (and is not)", s["h1"]))
    story.append(
        Paragraph(
            "SkyGuard AI is software that watches Automatic Weather Station–style observations and "
            "flags abnormal, inconsistent, or likely-faulty <b>data</b>. Think of it as a doctor for "
            "weather-station readings, not a weather forecast and not a flood model.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "For the MVP it uses <b>only three</b> meteorological parameters:",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Temperature in °C (<font face='Courier'>temperature_c</font>)",
                "Atmospheric pressure in hPa (<font face='Courier'>pressure_hpa</font>)",
                "Relative humidity in % (<font face='Courier'>humidity_pct</font>)",
            ],
            s,
        )
    )
    story.append(
        Paragraph(
            "Every observation also has a <font face='Courier'>station_id</font> and a UTC "
            "<font face='Courier'>timestamp</font>. Demo IDs such as AWS_001 and AWS_002 are "
            "<b>synthetic labels</b>, not official IMD station codes.",
            s["body"],
        )
    )
    story.append(Paragraph("Plain-language purpose", s["h2"]))
    story.append(
        Paragraph(
            "AWS networks feed monitoring used in weather and disaster-related services. If a station "
            "suddenly reports a nonsense spike, a stuck (frozen) value, or a missing stream, operators "
            "can be misled. The official problem asks for AI/ML software that detects those data "
            "problems, explains why, optionally suggests an estimated replacement value, and shows "
            "an analytical sensor-health signal.",
            s["body"],
        )
    )
    story.append(Paragraph("What we never claim", s["h2"]))
    story.append(
        bullets(
            [
                "This is not official IMD production software.",
                "Sample CSVs are synthetic. They are not real AWS or IMD observations.",
                "Anomaly Confidence Score is <b>not</b> a calibrated probability.",
                "Suggested values are estimates. Raw observations are never overwritten.",
                "Sensor health is an analytical indicator: “Possible sensor degradation — inspection recommended.” It is not a hardware-fault confirmation.",
                "ESP32 / Edge AI is documented as a future extension. It is not built.",
                "No login, no cloud, no Docker, no rainfall/wind/radar/forecast models.",
            ],
            s,
        )
    )

    # 2
    story.append(Paragraph("2. Official SIH problem we are answering", s["h1"]))
    story.append(
        Paragraph(
            "We only treat as official what the supplied problem statement contains. We do not invent "
            "IMD APIs, official accuracy targets, or hardware that was not provided.",
            s["body"],
        )
    )
    story.append(
        table(
            ["Field", "Value"],
            [
                ["Problem Statement ID", "26073"],
                ["Official title", "AI/ML-Based Intelligent Anomaly Detection for Automatic Weather Stations (AWS)"],
                ["Organization", "Ministry of Earth Sciences (MoES)"],
                ["Department", "India Meteorological Department"],
                ["Category / theme", "Software / Disaster Management"],
                ["Program", "Smart India Hackathon 2026"],
                ["Portal", "https://sih.gov.in/sih2026PS"],
                ["GitHub", "https://github.com/mohitt38/SkyGuard-AI"],
            ],
            s,
            col_widths=[42 * mm, 132 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Official goals (from the supplied PS)", s["h2"]))
    story.append(
        bullets(
            [
                "Detect anomalies in real-time AWS data streams.",
                "Identify sensor faults, spikes, frozen values, and communication errors.",
                "Learn normal temporal / seasonal patterns of T, P, RH (MVP: time features + Isolation Forest on a short synthetic series).",
                "Multivariate consistency among atmospheric parameters.",
                "Confidence scores and explainable reasoning.",
                "Possible sensor degradation / maintenance signal.",
                "Optional corrected / imputed values.",
                "Historical, simulated, or streaming data is allowed. We use labelled synthetic streams.",
            ],
            s,
        )
    )
    story.append(Paragraph("Official expected outputs", s["h2"]))
    story.append(
        bullets(
            [
                "Real-time anomaly alerts",
                "Severity and confidence scores",
                "Root-cause <i>classification</i> (we say probable category, not confirmed hardware root cause)",
                "Visualization dashboard",
                "Sensor health status",
                "Corrected-data estimation (optional in the PS; we implemented it in the MVP)",
            ],
            s,
        )
    )
    story.append(Paragraph("Official SIH evaluation weights (for awareness)", s["h2"]))
    story.append(
        table(
            ["Criterion", "Weight"],
            [
                ["Innovation &amp; Novelty", "25%"],
                ["Detection Accuracy", "20%"],
                ["Real-Time Capability", "15%"],
                ["Explainability", "10%"],
                ["Scalability", "10%"],
                ["Practical Deployability", "10%"],
                ["Visualization / UI", "5%"],
                ["Energy Efficiency", "5% — not measured; do not invent a joule figure"],
            ],
            s,
            col_widths=[90 * mm, 84 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "Suggested technologies in the PS include SHAP/LIME and Edge AI on ESP32. SHAP is optional "
            "in our extras; if it fails we rank feature deviations. ESP32 is future, not MVP.",
            s["body"],
        )
    )

    # 3
    story.append(Paragraph("3. What we actually built (MVP + later updates)", s["h1"]))
    story.append(
        Paragraph(
            "v0.1.0 is the first stable milestone: a functional MVP on GitHub <font face='Courier'>main</font>. "
            "It is a local layered monolith: Python FastAPI backend + SQLite + React dashboard. "
            "After that we added live city weather, two extra live-only detector layers, a demonstration fault, "
            "and a light branded dashboard that uses the team SkyGuard AI logo. Those later pieces are in this "
            "handbook as §24–§25.",
            s["body"],
        )
    )
    story.append(
        table(
            ["Capability", "Status now"],
            [
                ["Ingest one or many T/P/RH rows (REST or CSV replay)", "Implemented"],
                ["Validate schema, duplicates, numeric fields", "Implemented"],
                ["Synthetic clean series + labelled anomaly injection", "Implemented (seed 42)"],
                ["Rule detector (missing, frozen, jumps, envelopes)", "Implemented"],
                ["Statistical detector (causal rolling median + MAD robust z)", "Implemented"],
                ["Physical detector (RH 0–100, dew point ≤ T)", "Implemented"],
                ["Joint T/P/RH multivariate consistency (2+ variables)", "Implemented"],
                ["Isolation Forest on features from T, P, RH, time only", "Implemented"],
                ["Ensemble + type taxonomy + severity + confidence", "Implemented"],
                ["Evidence-based explanations (no fake LLM text)", "Implemented"],
                ["Suggested estimates (interpolation / median), raw untouched", "Implemented"],
                ["Analytical sensor-health score and trend", "Implemented"],
                ["WebSocket stream for replay and live ingest", "Implemented"],
                ["Dashboard: Home, Live, Alerts, Health, Scores, How it works", "Implemented"],
                ["Light UI + SkyGuard AI logo (transparent lockup)", "Implemented (after v0.1.0)"],
                ["Live city weather by browser location (OpenWeather)", "Implemented (after v0.1.0)"],
                ["Nearby public-weather points + local hourly baseline", "Implemented (live path only)"],
                ["Show sample fault (55 °C-class demonstration row)", "Implemented (after v0.1.0)"],
                ["pytest + Vitest + Ruff quality gate", "Implemented"],
                ["Official IMD AWS socket, ESP32, auth, forecasting", "NOT IMPLEMENTED / FUTURE"],
            ],
            s,
            col_widths=[118 * mm, 56 * mm],
        )
    )

    # 4
    story.append(Paragraph("4. How the system works end to end", s["h1"]))
    story.append(
        code_block(
            """
CSV / REST / replay
        │
   Pydantic validation   (reject bad IDs/timestamps; null T/P/RH allowed)
        │
   Store RAW observation in SQLite   (never overwrite with an estimate)
        │
   Detection ensemble
        ├── rules
        ├── robust statistics
        ├── physical (RH domain + Magnus dew point)
        ├── joint T/P/RH multivariate
        ├── spatial (live: nearby public-weather points)
        ├── seasonal (live: recent hour-of-day baseline)
        └── Isolation Forest  (skipped if model file missing)
        │
   Decide: is_anomaly?
        │  yes → type, severity, Anomaly Confidence Score, explanation,
        │         optional suggested T/P/RH, sensor-health snapshot
        │
   REST response + WebSocket event + React UI
            """,
            s,
        )
    )
    story.append(
        Paragraph(
            "One function, <font face='Courier'>detect_observation</font>, is used by the HTTP API, "
            "CSV replay, and the evaluation CLI. The frontend never re-implements detection math.",
            s["body"],
        )
    )
    story.append(Paragraph("Causal rule (important)", s["h2"]))
    story.append(
        Paragraph(
            "Rolling statistics and features for time <i>t</i> use only observations at or before <i>t</i> "
            "for that station. Live replay therefore cannot “see the future.” Linear interpolation "
            "may use a later point only in batch/evaluation when the series is already complete, and "
            "the method name says so.",
            s["body"],
        )
    )
    story.append(Paragraph("Core input example (synthetic)", s["h2"]))
    story.append(
        code_block(
            """
station_id     = AWS_001
timestamp      = 2026-01-01T10:00:00
temperature_c  = 25.4
pressure_hpa   = 1012.3
humidity_pct   = 71.0
            """,
            s,
        )
    )

    # 5
    story.append(Paragraph("5. Anomaly types the software can report", s["h1"]))
    story.append(
        Paragraph(
            "The UI and API show a <b>probable anomaly category</b>. This is not “the sensor board is burned.”",
            s["body"],
        )
    )
    story.append(
        table(
            ["Type", "Meaning in this project"],
            [
                ["SPIKE", "Abrupt jump vs the previous interval and/or a large robust z on one variable."],
                ["FROZEN_VALUE", "Same reading repeated for frozen_min_steps (default 6) consecutive observations."],
                ["COMMUNICATION_ERROR", "Missing / null T, P, or RH (dropout). Schema stays numeric."],
                ["RANGE_VIOLATION", "T or P outside the configurable demo sanity envelope (not an official IMD limit)."],
                ["PHYSICAL_INCONSISTENCY", "RH outside 0–100, or estimated dew point above air temperature (published formula)."],
                [
                    "MULTIVARIATE_ANOMALY",
                    "Two or more of T/P/RH deviate together from the recent causal baseline, or Isolation Forest is the only strong evidence.",
                ],
                [
                    "SPATIAL_INCONSISTENCY",
                    "Live path only: this temperature is far from nearby public-weather points while those neighbours agree with each other. Not official IMD AWS neighbours.",
                ],
            ],
            s,
            col_widths=[48 * mm, 126 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Type precedence (taxonomy, not label lookup)", s["h2"]))
    story.append(
        Paragraph(
            "Among fired <b>non-ML</b> layers the first match wins: COMMUNICATION_ERROR → FROZEN_VALUE → "
            "PHYSICAL_INCONSISTENCY → RANGE_VIOLATION → SPATIAL_INCONSISTENCY → MULTIVARIATE_ANOMALY → SPIKE. "
            "Isolation Forest always tags multivariate; that type is used only when no more specific layer fired. "
            "The detector does <b>not</b> read injection ground-truth labels.",
            s["body"],
        )
    )

    # 6
    story.append(Paragraph("6. Detectors, ensemble, confidence, explanations", s["h1"]))
    story.append(Paragraph("6.1 Rule layer", s["h2"]))
    story.append(
        Paragraph(
            "Thresholds live only in <font face='Courier'>config/skyguard.yaml</font>. Defaults are "
            "demo sanity settings, not official IMD operating limits.",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Missing / non-finite T, P, or RH → COMMUNICATION_ERROR.",
                "RH not in [0, 100] → PHYSICAL_INCONSISTENCY.",
                "T outside −20…55 °C or P outside 870…1080 hPa → RANGE_VIOLATION (configurable envelopes; 55 °C in the PS is an example, not a law).",
                "Same value for 6+ steps (epsilon 1e-6) → FROZEN_VALUE.",
                "One-variable jump (|ΔT|≥8 °C, |ΔP|≥8 hPa, |ΔRH|≥25, or large delta robust-z) → SPIKE.",
                "Two or more variables jump in the same interval → MULTIVARIATE_ANOMALY.",
            ],
            s,
        )
    )
    story.append(Paragraph("6.2 Statistical layer", s["h2"]))
    story.append(
        Paragraph(
            "Causal window default W = 36 (6 hours at a 10-minute interval). For each variable: "
            "median, MAD, robust z = 0.6745 × (x − median) / (MAD + ε). Flag if |z| ≥ 4. "
            "One variable → SPIKE. Two or more → MULTIVARIATE_ANOMALY.",
            s["body"],
        )
    )
    story.append(Paragraph("6.3 Physical layer", s["h2"]))
    story.append(
        Paragraph(
            "RH% is defined on [0, 100]. Dew point uses the August–Roche–Magnus form with Alduchov "
            "&amp; Eskridge 1996 coefficients (a = 17.625, b = 243.04). Flag if estimated Td exceeds "
            "air temperature by more than 0.3 °C. In this MVP dew point is <b>derived from the same T and RH</b>, "
            "so Td &gt; T only happens when RH &gt; 100%. The check is still a published-formula sanity test. "
            "We do not invent extra “impossible weather” rules.",
            s["body"],
        )
    )
    story.append(Paragraph("6.4 Joint / multivariate layer", s["h2"]))
    story.append(
        Paragraph(
            "Fires only when at least <font face='Courier'>joint_min_variables</font> (default 2) of T, P, RH "
            "are jointly unusual: |delta| ≥ the per-variable spike envelope, or |robust z| ≥ 4 versus the "
            "causal window. No fourth AWS sensor. No injection-label shortcut.",
            s["body"],
        )
    )
    story.append(Paragraph("6.5 Isolation Forest (ML)", s["h2"]))
    story.append(
        Paragraph(
            "Unsupervised. Trained on <b>clean</b> temporally earlier synthetic data (no row shuffle). "
            "Algorithm: Liu, Ting &amp; Zhou 2008; sklearn IsolationForest. Features are only T, P, RH "
            "and time: raw values, deltas, rolling median/MAD, hour/doy sine-cosine, dew-point and gap. "
            "n_estimators=100, contamination=auto, random_state=42, n_jobs=1.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "The ML layer fires only when sklearn <font face='Courier'>predict == -1</font> and the mapped "
            "score ≥ 0.50. A <b>user-facing alert from ML alone</b> additionally requires mapped score ≥ "
            "<font face='Courier'>ml_independent_min_score</font> (default <b>0.70</b>). Clean-validation "
            "mapped p99 on the measured train run was 0.5294, so 0.70 sits above typical inliers. "
            "A weak Isolation Forest score must not raise an alert by itself. If the model file is missing, "
            "ML score is 0 and other layers still run.",
            s["body"],
        )
    )
    story.append(Paragraph("6.6 Ensemble decision (D-017)", s["h2"]))
    story.append(
        code_block(
            """
combined = 0.30*rule + 0.25*statistical + 0.30*ml + 0.15*physical
is_anomaly =
    combined >= 0.50
    OR any of rule / statistical / physical / joint-multivariate fired
    OR (Isolation Forest predict == -1 AND mapped_score >= 0.70)

Anomaly Confidence Score = round(100 * max(combined, strongest fired layer))
Severity from combined: ≥0.85 CRITICAL, ≥0.70 HIGH, ≥0.55 MEDIUM, else LOW
            """,
            s,
        )
    )
    story.append(
        Paragraph(
            "Weights are a project design decision and are <b>not claimed optimal</b>. Joint-multivariate "
            "is an evidence/type layer, not a fifth weight. Spatial and seasonal are also evidence/type "
            "layers: if they fire they can raise <font face='Courier'>is_anomaly</font>, but they do not "
            "have their own ensemble weights.",
            s["body"],
        )
    )
    story.append(Paragraph("6.7 Explanations", s["h2"]))
    story.append(
        Paragraph(
            "Templates insert measured numbers only: “Temperature changed by +28.7°C compared with the "
            "previous observation interval.” ML uses SHAP TreeExplainer when the optional extra works; "
            "otherwise features are ranked by deviation from the training median. Never invent a story. "
            "Never call the score a probability.",
            s["body"],
        )
    )
    story.append(Paragraph("6.8 Spatial layer (live path only)", s["h2"]))
    story.append(
        Paragraph(
            "When live weather is fetched, the backend also asks Open-Meteo for four nearby public-weather "
            "points (~0.35°, about 40 km). If this station’s temperature differs from the neighbour median "
            "by at least the spike envelope, and those neighbours agree with each other (spread ≤ 4 °C), "
            "the layer fires as <font face='Courier'>SPATIAL_INCONSISTENCY</font>. "
            "This is <b>not</b> an official IMD neighbour network.",
            s["body"],
        )
    )
    story.append(Paragraph("6.9 Seasonal / hour baseline (live path only)", s["h2"]))
    story.append(
        Paragraph(
            "The live path also stores recent hourly medians for this location (about 14 days of public "
            "hourly data). If temperature is at least 10 °C from the typical value for this hour of day "
            "(and n ≥ 7), the layer fires as <font face='Courier'>SPIKE</font>. "
            "This is <b>not</b> a 30-year climate normal.",
            s["body"],
        )
    )

    # 7
    story.append(Paragraph("7. Corrections and sensor health", s["h1"]))
    story.append(Paragraph("Suggested / estimated values", s["h2"]))
    story.append(
        bullets(
            [
                "If previous and next finite values exist → linear interpolation.",
                "Else if a past window exists → causal rolling median.",
                "If there is no history → no suggestion (null).",
                "Humidity estimates are clipped to [0, 100].",
                "UI label: Suggested value / Estimated correction. Raw 55.0°C stays 55.0°C in SQLite.",
            ],
            s,
        )
    )
    story.append(Paragraph("Sensor health (analytical only)", s["h2"]))
    story.append(
        code_block(
            """
health = 100
  - 40 * missing_rate
  - 35 * anomaly_rate
  - 15 * min(1, frozen_events / 3)
  - 10 * min(1, spike_count / 5)
health = clip(health, 0, 100)

Lookback default 24 hours.
Trend = worsening if recent-half anomaly_rate exceeds earlier-half by ≥ 0.05.
Warning if health < 75:
  "Possible sensor degradation — inspection recommended."
            """,
            s,
        )
    )

    # 8
    story.append(Paragraph("8. Data: synthetic generation and injection", s["h1"]))
    story.append(
        Paragraph(
            "No verified public or official IMD dataset was supplied in the problem statement, so the "
            "committed sample is <b>synthetic and labelled as synthetic</b>. Generation heuristics are "
            "not climatology.",
            s["body"],
        )
    )
    story.append(
        table(
            ["File", "What it is"],
            [
                ["data/sample/aws_sample_clean.csv", "Clean synthetic series (seed 42, 7 days, 10-min, 2 stations ≈ 2016 rows)."],
                ["data/sample/aws_sample.csv", "Same series after labelled injections."],
                ["data/sample/aws_sample_labels.csv", "Ground truth: type, variable, event_id, step_in_event, originals."],
            ],
            s,
            col_widths=[62 * mm, 112 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "Injection mix (config weights): SPIKE 0.35, FROZEN_VALUE 0.20, COMMUNICATION_ERROR 0.20, "
            "PHYSICAL_INCONSISTENCY 0.15, MULTIVARIATE_ANOMALY 0.10. Frozen holds the start-row value "
            "for 8 steps; the first labelled frozen row still equals the pre-hold observation. The "
            "detector can only call FROZEN after 6 identical readings. Evaluation therefore has a "
            "“detectable window” so those prefix rows are not treated as detector faults. Labels themselves "
            "are not rewritten.",
            s["body"],
        )
    )

    # 9
    story.append(Paragraph("9. Tech stack (every layer)", s["h1"]))
    story.append(
        table(
            ["Layer", "Choice", "Why (project decision)"],
            [
                ["Language", "Python 3.13.2 verified (pyproject says ≥3.11; 3.11 not re-tested)", "Available laptop interpreter"],
                ["API", "FastAPI + Pydantic v2 + Uvicorn", "Typed local HTTP + OpenAPI at /docs"],
                ["Data / math", "Pandas, NumPy, SciPy", "CSV, windows, robust stats"],
                ["ML", "scikit-learn Isolation Forest", "Unsupervised, small tabular, explainable enough"],
                ["Explain (optional)", "shap extra; deviation-rank fallback", "PS suggests XAI; must not crash without SHAP"],
                ["ORM / DB", "SQLAlchemy 2 + SQLite", "Local demo; types kept PostgreSQL-friendly"],
                ["Config", "config/skyguard.yaml + SKYGUARD_ env", "Thresholds not hard-coded"],
                ["Frontend", "React 19 + TypeScript + Vite 6", "Fast local dashboard"],
                ["Charts", "Recharts", "T/P/RH traces + anomaly markers"],
                ["Realtime", "WebSocket /api/v1/stream", "Simulated stream, labelled as such"],
                ["Backend tests", "pytest", "Detectors, API, replay, eval helpers"],
                ["Frontend tests", "Vitest + Testing Library", "Cards, confidence wording"],
                ["Lint", "Ruff (line length 120)", "Style without a heavy formatter war"],
                ["Packaging", "pyproject.toml at repo root", "pip install -e \".[dev]\""],
            ],
            s,
            col_widths=[32 * mm, 68 * mm, 74 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "<b>Not in the MVP:</b> Docker, Kubernetes, Redis, Kafka, cloud GPUs, authentication, "
            "mobile app, chatbot, LLM, computer vision, rainfall/NWP.",
            s["body"],
        )
    )

    # 10
    story.append(Paragraph("10. Repository map", s["h1"]))
    story.append(
        table(
            ["Path", "Role"],
            [
                ["backend/app/api", "HTTP + WebSocket routes (no detection math here)"],
                ["backend/app/services/detection", "Rules, stats, physical, multivariate, ensemble"],
                ["backend/app/ml", "Features, train, persist, infer, SHAP/fallback"],
                ["backend/app/db", "SQLAlchemy models and session"],
                ["backend/app/schemas", "Pydantic request/response models"],
                ["backend/tests", "pytest suite"],
                ["frontend/src/pages", "Home, Live, Alerts, Health, Scores, How it works"],
                ["frontend/src/components", "AnomalyCard, layout, status pills"],
                ["scripts/", "generate, inject, train, evaluate"],
                ["data/sample/", "Committed synthetic CSVs"],
                ["config/skyguard.yaml", "Seeds, thresholds, weights"],
                ["docs/", "CONTEXT (source of truth) and the rest of the handbook set"],
                ["artifacts/", "SQLite, Isolation Forest, eval JSON — gitignored"],
                [".env.example", "Copy to .env; no secrets required"],
            ],
            s,
            col_widths=[52 * mm, 122 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Documentation set (read in this order if you are new)", s["h2"]))
    story.append(
        table(
            ["File", "Purpose"],
            [
                ["docs/CONTEXT.md", "Source of truth. Wins conflicts."],
                ["docs/PRD.md", "Requirements IDs"],
                ["docs/ARCHITECTURE.md", "How pieces connect"],
                ["docs/DATA_AND_ML.md", "Features, detectors, measured metrics"],
                ["docs/API.md", "HTTP / WebSocket contract"],
                ["docs/SETUP_AND_RUN.md", "Install and run book"],
                ["docs/PROJECT_GUIDEBOOK.md", "Short human handoff"],
                ["docs/TEAM_GUIDE.md", "Who owns what"],
                ["docs/PRESENTATION_GUIDE.md", "Demo / viva script"],
                ["docs/ASSUMPTIONS_AND_LIMITATIONS.md", "What we are not"],
                ["README.md", "Public repo front page"],
            ],
            s,
            col_widths=[62 * mm, 112 * mm],
        )
    )

    # 11
    story.append(Paragraph("11. Start from zero — full Windows setup", s["h1"]))
    story.append(
        Paragraph(
            "You do <b>not</b> need AWS hardware, an ESP32, Docker, or cloud accounts. Primary "
            "environment is Windows. Quality gate was run on Python 3.13.2 and Node 22.14.0.",
            s["body"],
        )
    )
    story.append(Paragraph("Step 0 — install tools (once per laptop)", s["h2"]))
    story.append(
        bullets(
            [
                "Python 3.13.x from python.org (tick “Add python.exe to PATH”).",
                "Node.js 20 LTS or newer (includes npm).",
                "Git.",
                "A code editor (Cursor / VS Code).",
            ],
            s,
        )
    )
    story.append(Paragraph("Step 1 — get the code", s["h2"]))
    story.append(
        code_block(
            """
git clone https://github.com/mohitt38/SkyGuard-AI.git
cd SkyGuard-AI
            """,
            s,
        )
    )
    story.append(
        Paragraph(
            "If the folder is already at D:\\Office\\College, skip clone and open that directory.",
            s["body"],
        )
    )
    story.append(Paragraph("Step 2 — environment file", s["h2"]))
    story.append(code_block("copy .env.example .env", s))
    story.append(
        Paragraph(
            "Default values are enough. No API keys. Optional later: SKYGUARD_DATA_PATH for an external verified dataset (not bundled).",
            s["body"],
        )
    )
    story.append(Paragraph("Step 3 — Python virtual environment and backend", s["h2"]))
    story.append(
        code_block(
            """
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
            """,
            s,
        )
    )
    story.append(
        Paragraph(
            "This installs the <font face='Courier'>app</font> package from backend/ plus pytest and Ruff. "
            "Optional explain extra: <font face='Courier'>pip install -e \".[dev,explain]\"</font> for SHAP.",
            s["body"],
        )
    )
    story.append(Paragraph("Step 4 — frontend packages", s["h2"]))
    story.append(
        code_block(
            """
cd frontend
npm install
cd ..
            """,
            s,
        )
    )
    story.append(Paragraph("Step 5 — (recommended) regenerate data, train, evaluate", s["h2"]))
    story.append(
        Paragraph(
            "A committed sample already exists. Regenerating is how you reproduce the pipeline. "
            "These commands <b>overwrite</b> the sample CSVs. They remain synthetic.",
            s["body"],
        )
    )
    story.append(
        code_block(
            """
python scripts/generate_synthetic_data.py
python scripts/inject_anomalies.py
python scripts/train_model.py
python scripts/evaluate.py
            """,
            s,
        )
    )
    story.append(
        bullets(
            [
                "generate → data/sample/aws_sample_clean.csv",
                "inject → aws_sample.csv + aws_sample_labels.csv",
                "train → artifacts/models/isolation_forest.joblib + metadata.json (gitignored)",
                "evaluate → artifacts/evaluation/&lt;timestamp&gt;.json and latest.json",
            ],
            s,
        )
    )
    story.append(
        Paragraph(
            "If you skip training, the API still starts. Isolation Forest is skipped; rules/stats/physical/joint still run.",
            s["body"],
        )
    )
    story.append(Paragraph("Step 6 — start the backend (terminal A)", s["h2"]))
    story.append(
        code_block(
            """
.venv\\Scripts\\activate
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
            """,
            s,
        )
    )
    story.append(
        bullets(
            [
                "Liveness: http://127.0.0.1:8000/health  (model_loaded true after a successful train)",
                "Interactive API: http://127.0.0.1:8000/docs",
                "SQLite is created automatically at artifacts/skyguard.sqlite",
            ],
            s,
        )
    )
    story.append(Paragraph("Step 7 — start the frontend (terminal B)", s["h2"]))
    story.append(
        code_block(
            """
cd frontend
npm run dev
            """,
            s,
        )
    )
    story.append(Paragraph("Open http://localhost:5173 — this is the dashboard.", s["body"]))
    story.append(Paragraph("Linux / macOS differences", s["h2"]))
    story.append(
        code_block(
            """
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
# then the same pip / scripts / uvicorn / npm commands
            """,
            s,
        )
    )
    story.append(Paragraph("Copy-paste first-time sequence (Windows, this machine)", s["h2"]))
    story.append(
        code_block(
            """
cd /d D:\\Office\\College
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
python scripts/generate_synthetic_data.py
python scripts/inject_anomalies.py
python scripts/train_model.py
python scripts/evaluate.py
pytest backend/tests -q
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
            """,
            s,
        )
    )
    story.append(
        code_block(
            """
cd /d D:\\Office\\College\\frontend
npm install
npm run dev
            """,
            s,
        )
    )

    # 12
    story.append(Paragraph("12. Daily commands (train, evaluate, test, demo)", s["h1"]))
    story.append(
        table(
            ["What you want", "Command (venv active, repo root unless noted)"],
            [
                ["Run backend tests", "pytest backend/tests -q"],
                ["Run frontend tests", "cd frontend then npm test"],
                ["Lint Python", "ruff check backend scripts"],
                ["Typecheck UI", "cd frontend then npx tsc -b"],
                ["Reset demo DB", "Stop uvicorn; delete artifacts/skyguard.sqlite"],
                ["Start replay via API", "POST http://127.0.0.1:8000/api/v1/replay/start"],
                ["Stop replay", "POST http://127.0.0.1:8000/api/v1/replay/stop"],
            ],
            s,
            col_widths=[52 * mm, 122 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "Change thresholds only in <font face='Courier'>config/skyguard.yaml</font>. "
            "If you change behaviour, update CONTEXT.md / DATA_AND_ML.md in the same change. "
            "Never paste a metric you did not measure.",
            s["body"],
        )
    )

    # 13
    story.append(Paragraph("13. Dashboard pages and how to demo", s["h1"]))
    story.append(
        table(
            ["Tab on screen", "What to show a teammate or judge"],
            [
                ["Home", "Latest T/P/RH (prefers the saved LIVE_ place), recent alerts, health snapshot. First tab."],
                ["Live", "Get city weather (location or city name), Show sample fault, or Play saved series. After a fault, Alert raised sits above the charts. Healthy city weather is often flat — that is expected."],
                ["Alerts", "Defaults to the live place. Filter by type / how serious / min score. Empty LIVE_ list is normal. Use All stations or the sample fault to see alerts."],
                ["Health", "Route is /sensor-health (not /health — that URL is the API liveness JSON). Update fetches a new reading. Score and trend. Analytical only."],
                ["Scores", "Numbers from python scripts/evaluate.py only. Empty until that command is run on this host."],
                ["How it works", "Seven layers listed; live nearby/hourly notes; confidence ≠ probability; not IMD AWS; no ESP32 connected."],
            ],
            s,
            col_widths=[40 * mm, 134 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Seven-step demo script", s["h2"]))
    story.append(
        bullets(
            [
                "Start backend (:8001) and frontend (:5173), or open https://skyguardai-live.vercel.app. Open Home. Say: three variables only. The dashboard is a product UI — no SIH / PS 26073 text on screen.",
                "Live → Get city weather. Allow location, or type a city (example: Udaipur). Show LIVE_&lt;CITY&gt; T/P/RH. Say: public city API, not an IMD Automatic Weather Station. A flat chart is healthy weather.",
                "Live → Show sample fault. Point at Alert raised (plain-English type, how serious, score), then the evidence card. Say it is a demo row, not city weather.",
                "Live → Play saved series for the full labelled synthetic file if you need stuck / missing / jump variety. Stop ends the replay.",
                "Alerts: live place may be empty. All stations shows DEMO_FAULT / replay alerts.",
                "Health at /sensor-health: Update for a new reading. Score and trend. Analytical only — not a failure date.",
                "Scores: measured synthetic-injection numbers only. How it works: layers + honest operating notes.",
            ],
            s,
        )
    )
    story.append(Paragraph("Hinglish screen map (Vandita / Sakina)", s["h2"]))
    story.append(
        Paragraph(
            "Judge ke saamne English bolna. Screen seekhne ke liye ye short map use karo.",
            s["body"],
        )
    )
    story.append(
        table(
            ["Screen pe", "Matlab"],
            [
                ["Home", "Pehla page. Latest temperature, pressure, humidity + last alert."],
                ["Live", "Yahan se data aata hai."],
                ["Get city weather", "Asli public city weather. Aksar alert nahi aayega — yeh theek hai."],
                ["Show sample fault", "55.4 °C demo row. Alert dikhane ke liye yahi dabao."],
                ["Play saved series / Stop", "Poori synthetic file chalti hai / rukti hai."],
                ["Alert raised", "Red strip: kya galat, kitna serious, score."],
                ["Alerts", "Saari events ki table. Row pe click = evidence."],
                ["Health → Update", "Nayi reading lao. Ye hardware test nahi hai."],
                ["Scores", "evaluate.py ke numbers. Empty = is host pe run nahi hua."],
                ["How it works", "Kaise detect hota hai. SIH text yahan bhi nahi."],
            ],
            s,
            col_widths=[48 * mm, 126 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "<b>Demo (Hinglish):</b> Live URL kholo → Live → Show sample fault → Alert raised pe ungli rakho → "
            "Alerts pe table dikhao → bolo “yeh demonstration row hai, city weather nahi.” "
            "Get city weather sirf healthy feed dikhane ke liye.",
            s["callout"],
        )
    )

    # 14
    story.append(Paragraph("14. API and WebSocket", s["h1"]))
    story.append(Paragraph("Base URL: http://127.0.0.1:8000  ·  JSON snake_case  ·  times ISO-8601.", s["body"]))
    story.append(
        table(
            ["Method", "Path", "Purpose"],
            [
                ["GET", "/health", "Liveness + model_loaded"],
                ["POST", "/api/v1/observations", "Ingest one row, detect, persist"],
                ["POST", "/api/v1/observations/batch", "Ingest many rows"],
                ["GET", "/api/v1/observations", "List stored observations"],
                ["GET", "/api/v1/anomalies", "Filterable anomaly list"],
                ["GET", "/api/v1/anomalies/{id}", "One anomaly + evidence"],
                ["GET", "/api/v1/sensors/{id}/health", "Health snapshot"],
                ["GET", "/api/v1/sensors/{id}/timeline", "Chart points"],
                ["POST", "/api/v1/weather/live", "OpenWeather by lat/lon + Open-Meteo context"],
                ["POST", "/api/v1/weather/demo-fault", "One 55 °C-class demonstration row"],
                ["POST", "/api/v1/replay/start", "Begin CSV replay"],
                ["POST", "/api/v1/replay/stop", "Cancel replay"],
                ["WS", "/api/v1/stream", "Live observation + anomaly events"],
                ["GET", "/api/v1/evaluation/summary", "latest.json metrics"],
                ["GET", "/api/v1/model/info", "Isolation Forest metadata"],
            ],
            s,
            col_widths=[22 * mm, 68 * mm, 84 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "No auth endpoints. No cloud webhooks. Full examples: docs/API.md.",
            s["body"],
        )
    )

    # 15
    story.append(Paragraph("15. Measured evaluation (do not invent numbers)", s["h1"]))
    story.append(
        Paragraph(
            "These numbers come from <font face='Courier'>python scripts/evaluate.py</font> on labelled "
            "synthetic injections (21 Sep 2026, 08:49:22 UTC, seed 42, model 20260921T084845Z, artifact "
            "artifacts/evaluation/20260921T084922Z.json). They are <b>not</b> official IMD operational accuracy.",
            s["body"],
        )
    )
    story.append(Paragraph("Headline = detectable window (frozen prefix FN excluded; labels not rewritten)", s["h2"]))
    story.append(
        table(
            ["Metric", "Value"],
            [
                ["Precision", "0.4674"],
                ["Recall", "1.0"],
                ["F1", "0.637"],
                ["False-alarm rate", "0.0519"],
                ["Event-level recall", "1.0 (50 / 50 injected events)"],
                ["Confusion", "TP 86, FP 98, FN 0, TN 1789 (n = 1973 scored rows)"],
                ["All-labelled-rows P / R / F1", "0.4674 / 0.6667 / 0.5495 (FN 43 = frozen prefix)"],
                ["Processing p50 / p95", "16.098 / 27.948 ms"],
                ["Correction MAE / RMSE", "1.0701 / 2.6635 (n = 103)"],
                ["Clean-val IF mapped p99 vs floor", "0.5294 vs independent floor 0.70"],
            ],
            s,
            col_widths=[62 * mm, 112 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Per-type on the detectable window", s["h2"]))
    story.append(
        table(
            ["Type", "Precision", "Recall", "F1", "Support"],
            [
                ["COMMUNICATION_ERROR", "1.0", "1.0", "1.0", "24"],
                ["FROZEN_VALUE", "1.0", "1.0", "1.0", "27"],
                ["PHYSICAL_INCONSISTENCY", "0.8182", "1.0", "0.9", "9"],
                ["MULTIVARIATE_ANOMALY", "0.3077", "1.0", "0.4706", "4"],
                ["SPIKE", "0.1651", "0.9", "0.2791", "20"],
            ],
            s,
            col_widths=[50 * mm, 31 * mm, 31 * mm, 31 * mm, 31 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "How to read this honestly: event-level recall is the fair headline for frozen/missing "
            "windows. Multivariate type recall is 1.0 on the 4 injected joint rows; type precision is "
            "lower because snap-back rows can also look jointly unusual. Spike type precision is low "
            "for the same nearby-row reason. Re-run evaluate.py after any detector or config change "
            "and replace these numbers from the new JSON.",
            s["body"],
        )
    )

    # 16
    story.append(Paragraph("16. Git workflow after the first push", s["h1"]))
    story.append(
        Paragraph(
            "<font face='Courier'>main</font> is the stable v0.1.0 baseline. Do not experiment directly on main.",
            s["body"],
        )
    )
    story.append(
        code_block(
            """
main   ←  v0.1.0 Functional MVP  (do not break this casually)
  ├── feature/improve-multivariate-detection
  ├── feature/improve-spike-precision
  └── feature/shap-explainability

Later tags (planned, not created yet):
  v0.2.0 Improved detection
  v0.3.0 Advanced explainability
  v1.0.0 Final SIH / FYP version
            """,
            s,
        )
    )
    story.append(
        code_block(
            """
git checkout main
git pull
git checkout -b feature/improve-spike-precision
# ... work, test ...
git add <only the files you changed>
git commit -m "explain why, not just what"
# open a PR only when the team asks
            """,
            s,
        )
    )
    story.append(
        bullets(
            [
                "Never commit .env, artifacts/, node_modules, or caches.",
                "Never invent metrics in a commit message.",
                "Never force-push main.",
            ],
            s,
        )
    )

    # 17
    story.append(Paragraph("17. Team roles and viva talking points", s["h1"]))
    story.append(
        table(
            ["Person", "Primary folders", "Must be able to explain"],
            [
                [
                    "Mohit",
                    "backend/app/ml, services, api, db",
                    "Isolation Forest, why not deep learning first, ensemble weights (not optimal), confidence ≠ probability, temporal split / leakage, D-017 (weak IF cannot alert alone).",
                ],
                [
                    "Vandita",
                    "frontend/",
                    "Page map, SkyGuard logo / light layout, live vs replay vs sample fault, raw vs estimated, empty LIVE_ explorer, Anomaly Confidence Score wording.",
                ],
                [
                    "Sakina",
                    "scripts/, data/, tests/, docs/",
                    "How clean series and labels are made, why data is synthetic, event vs row metrics, frozen prefix methodology, test strategy.",
                ],
            ],
            s,
            col_widths=[28 * mm, 48 * mm, 98 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "All three must run the full demo before any presentation. Ownership is workload, not secrecy.",
            s["body"],
        )
    )

    # 18
    story.append(Paragraph("18. Language rules, limitations, troubleshooting", s["h1"]))
    story.append(Paragraph("Never say / say instead", s["h2"]))
    story.append(
        table(
            ["Do not say", "Say instead"],
            [
                ["98% accurate / production ready for IMD", "Report the measured JSON, or “not yet evaluated”"],
                ["Hardware power failure confirmed", "Probable anomaly category: SPIKE + evidence"],
                ["This is real IMD AWS data", "Synthetic replay, or public city weather — not an IMD AWS"],
                ["Confidence 93% probability", "Anomaly Confidence Score 93/100"],
                ["Corrected true temperature", "Suggested / estimated value"],
                ["ESP32 deployment is working", "ESP32 is a documented future extension"],
                ["Sensor hardware is damaged", "Possible sensor degradation — inspection recommended"],
            ],
            s,
            col_widths=[78 * mm, 96 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Limitations (short list)", s["h2"]))
    story.append(
        bullets(
            [
                "Synthetic labelled file is still the evaluation ground truth; no official IMD dump in the repo.",
                "Three variables only. No wind, rain, or radiation.",
                "Live neighbours are public-weather points, not official AWS neighbours.",
                "Isolation Forest can flag rare but genuine weather as unusual.",
                "Energy efficiency (5% SIH weight) is not measured.",
                "No authentication; local demo only.",
                "Python 3.11 was not executed in the quality-gate pass.",
            ],
            s,
        )
    )
    story.append(Paragraph("Troubleshooting", s["h2"]))
    story.append(
        table(
            ["Symptom", "Check"],
            [
                ["uvicorn not found", "Activate .venv; pip install -e \".[dev]\""],
                ["ModuleNotFoundError: app", "Use --app-dir backend or pip install -e . from root"],
                ["Frontend cannot reach API", "Backend on :8000; CORS; VITE_API_BASE / Vite proxy"],
                ["Isolation Forest missing", "python scripts/train_model.py — other detectors still work"],
                ["SHAP import error", "App falls back to deviation ranking"],
                ["Empty Evaluation page", "python scripts/evaluate.py"],
                ["Get city weather fails", "OPENWEATHER_API_KEY in .env (not OPENAI_API_KEY); allow browser location or type a city; localhost or HTTPS"],
                ["Live page is flat / no alert", "City weather is usually clean. Use Show sample fault or Play saved series"],
                ["/health in the browser is JSON", "Open the Health tab (/sensor-health), not /health"],
                ["Database locked", "Only one uvicorn; stop the other"],
                ["Port 8000 in use", "Change --port and VITE_API_BASE"],
            ],
            s,
            col_widths=[58 * mm, 116 * mm],
        )
    )

    # 19
    story.append(Paragraph("19. Viva question bank (copy answers)", s["h1"]))
    story.append(
        Paragraph(
            "Learn these answers. Do not decorate them with numbers you did not measure.",
            s["body"],
        )
    )
    viva = [
        (
            "What is anomaly detection here?",
            "Finding T/P/RH observations that do not fit the recent pattern or a simple physical domain — "
            "likely faulty or internally inconsistent data, not a weather forecast.",
        ),
        (
            "Why Isolation Forest?",
            "Low-dimension tabular unsupervised problem; fast; standard baseline; enough for an explainable "
            "MVP. We still keep rules and statistics so a missing model file does not kill the demo. "
            "Source: Liu, Ting, Zhou, ICDM 2008; sklearn implementation.",
        ),
        (
            "Why not deep learning?",
            "A 3-variable series does not need a deep model for a first system. Deep models are harder to "
            "explain, easier to overfit on synthetic data, and heavier to demo. They are a possible later "
            "comparison, not a missing official requirement.",
        ),
        (
            "What is a frozen sensor in your software?",
            "The same numeric value repeated for N consecutive steps (default 6). That can indicate a stuck "
            "report. We do not assert the physical cause (power, wiring, shield).",
        ),
        (
            "How do you tell genuine weather from a sensor fault?",
            "We cannot do that perfectly. Genuine extremes can look anomalous. Neighbour stations (official "
            "example) would help; they are future work. Forecasts are out of scope. We report evidence, not certainty.",
        ),
        (
            "How did you create labels?",
            "The injector writes the type and variable it changed, plus event_id and step_in_event. Labels "
            "are for synthetic evaluation, not human-labelled IMD storms.",
        ),
        (
            "Is confidence a probability?",
            "No. It is 100 × max(combined ensemble score, strongest fired layer). We have not calibrated it. "
            "The UI says Anomaly Confidence Score.",
        ),
        (
            "How do you prevent false alarms?",
            "Causal robust statistics, specific-layer evidence, and a strong Isolation Forest floor (0.70) "
            "so a weak ML score cannot alert alone. We still expect false alarms on rare real weather. FAR "
            "is reported from evaluation when run (0.0519 on the last synthetic run).",
        ),
        (
            "Can this work in real time?",
            "Each observation is processed with a short per-station history. We demonstrate that with CSV "
            "replay and measured processing_ms. We have not connected a live IMD socket — none was provided.",
        ),
        (
            "Why is ESP32 optional?",
            "The PS lists Edge AI on ESP32 as suggested technology. The required outcome is software "
            "detection, alerts, and a dashboard. We did not block the MVP on hardware we do not have.",
        ),
        (
            "Did you use official IMD data?",
            "No file in this repo is official IMD data. The sample is synthetic and labelled as such.",
        ),
        (
            "Is this 98% accurate?",
            "We do not say that. Quote the Evaluation JSON or say it is not measured on this machine.",
        ),
        (
            "What is the dew-point check?",
            "Magnus approximation with Alduchov and Eskridge 1996 coefficients. Estimated dew point should "
            "not exceed air temperature. In this MVP dew point is derived from the same T and RH, so Td > T "
            "occurs only when RH > 100%. Still a published-formula sanity test.",
        ),
        (
            "How can it scale?",
            "Every row has station_id; buffers are per station. MVP is one process on a laptop. Horizontal "
            "scale is future engineering, not a claim we have load-tested a cluster.",
        ),
    ]
    for q, a in viva:
        story.append(Paragraph(q, s["h3"]))
        story.append(Paragraph(a, s["body"]))

    # 21
    story.append(Paragraph("21. Plan to improve accuracy (roadmap — not done yet)", s["h1"]))
    story.append(
        Paragraph(
            "v0.1.0 is a working MVP, not a finished accuracy paper. The last measured synthetic run "
            "(seed 42, 21 Sep 2026) had detectable-window precision <b>0.4674</b>, recall <b>1.0</b>, "
            "F1 <b>0.637</b>, FAR <b>0.0519</b>. Spike type precision and multivariate type precision "
            "are the weak spots. <b>Nothing in this section is already implemented</b> unless you later "
            "mark it done in CONTEXT.md after a real re-evaluation.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "Rule: never “improve accuracy” by rewriting labels, hard-coding the expected type, or typing "
            "a nicer number into the slides. Re-run <font face='Courier'>python scripts/evaluate.py</font> "
            "and quote the new JSON.",
            s["callout"],
        )
    )
    story.append(Paragraph("21.1 What “better accuracy” means for us", s["h2"]))
    story.append(
        Paragraph(
            "Do not optimize only F1 or only recall. A useful next version should try to move these "
            "together, then explain any trade-off:",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Row-level precision (fewer false alarms on unlabelled rows).",
                "Row-level recall on the detectable window (do not hide frozen prefix by deleting labels).",
                "False-alarm rate.",
                "Event-level recall (keep near 1.0 if possible).",
                "Per-type F1, especially SPIKE and MULTIVARIATE_ANOMALY.",
                "Processing time still in the tens of milliseconds on a laptop.",
            ],
            s,
        )
    )
    story.append(Paragraph("21.2 Why the current scores look the way they do", s["h2"]))
    story.append(
        table(
            ["Observed issue", "Likely cause", "Honest next experiment"],
            [
                [
                    "Precision 0.47 / FAR 5.2%",
                    "Nearby unlabelled rows after a real injection (snap-back) look like jumps",
                    "Study FP rows in evaluate output; do not relabel them as anomalies just to raise precision",
                ],
                [
                    "Spike type precision 0.17",
                    "Other unusual rows also classified SPIKE",
                    "Tighten univariate vs joint taxonomy; inspect recovery rows",
                ],
                [
                    "Multivariate type precision 0.31",
                    "Joint layer fires on snap-back of T+P+RH after an injected joint hit",
                    "Optional: suppress the first return-to-baseline if it mirrors the last alert (document it)",
                ],
                [
                    "Frozen prefix FN on all-labelled audit",
                    "Detector needs 6 identical values; first rows are labelled but not yet frozen",
                    "Keep current methodology; do not call prefix a model failure",
                ],
            ],
            s,
            col_widths=[42 * mm, 62 * mm, 70 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("21.3 Step-by-step accuracy plan (do in this order)", s["h2"]))
    story.append(Paragraph("Phase 0 — freeze the baseline (1 evening)", s["h3"]))
    story.append(
        bullets(
            [
                "Do not edit main for experiments. Branch: feature/improve-detection-metrics.",
                "Record current artifact: artifacts/evaluation/20260921T084922Z.json and model 20260921T084845Z.",
                "Write down target questions: “Can we raise precision without dropping event recall below 0.95?”",
            ],
            s,
        )
    )
    story.append(Paragraph("Phase 1 — understand errors, do not tune yet (1–2 days)", s["h3"]))
    story.append(
        bullets(
            [
                "Add a temporary error dump in evaluation (station, time, true type, pred type, which layers fired). Delete the dump before commit if it is huge.",
                "Classify FPs: snap-back after spike, IF-only near-normal, envelope edge, humidity clip.",
                "Classify FNs: only on detectable window. If FN is frozen prefix, ignore for tuning.",
                "Share a one-page error table with the team before changing thresholds.",
            ],
            s,
        )
    )
    story.append(Paragraph("Phase 2 — config tuning on validation only (1 day)", s["h3"]))
    story.append(
        bullets(
            [
                "Change only config/skyguard.yaml: spike envelopes, robust_z_threshold, ml_independent_min_score, frozen_min_steps, ensemble weights.",
                "Use a validation slice (later clean time, or a second seed) — not the same test you will report.",
                "Re-run generate → inject → train → evaluate after each small change. One knob at a time.",
                "Keep ml_independent_min_score above clean-validation mapped p99 (last run p99 = 0.5294, floor = 0.70).",
                "If FAR falls but event recall collapses, revert. Do not “win” precision by missing freezes.",
            ],
            s,
        )
    )
    story.append(Paragraph("Phase 3 — detection logic (feature branches)", s["h3"]))
    story.append(
        table(
            ["Branch idea", "What to try", "Success check"],
            [
                [
                    "feature/improve-spike-precision",
                    "Do not call SPIKE on the first row after a just-flagged spike if it returns toward the pre-spike baseline",
                    "Spike type precision up; event recall still high",
                ],
                [
                    "feature/improve-multivariate-detection",
                    "Require joint evidence on ≥2 variables; ignore IF type when a univariate rule already fired (already in v0.1.0 — extend carefully)",
                    "Multivariate type precision up; recall on the 4 joint injections stays 1.0",
                ],
                [
                    "feature/shap-explainability",
                    "Install shap extra; verify explanations still use real feature names",
                    "Does not need to raise F1; must not break tests",
                ],
            ],
            s,
            col_widths=[52 * mm, 72 * mm, 50 * mm],
        )
    )
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("Phase 4 — better data (biggest real gain)", s["h3"]))
    story.append(
        bullets(
            [
                "If you get a verified public AWS series (license allows use): follow docs/DATA_AND_ML.md §20 checklist. Store it outside Git. Never call it IMD unless the source says so.",
                "More days / more stations in synthetic data only helps if the injection mix stays realistic. Do not flood the set with easy spikes just to raise F1.",
                "Official PS example mentions neighbouring stations. Spatial compare (same T/P/RH on a neighbour) is the best scientific path to “is this weather or a fault?” — it is FUTURE, not in v0.1.0.",
                "Longer history enables real seasonal patterns. Current series is 7 days.",
            ],
            s,
        )
    )
    story.append(Paragraph("Phase 5 — model extras (only after Phase 1–2)", s["h3"]))
    story.append(
        bullets(
            [
                "Compare Isolation Forest to LOF or One-Class SVM on the same features. Keep Isolation Forest as default unless the other model wins on validation AND stays explainable.",
                "Probability calibration (Platt / isotonic) is required before you may say “probability.” Until then keep “Anomaly Confidence Score.”",
                "Do not add deep learning just for the slide. A 3-variable demo does not need it.",
            ],
            s,
        )
    )
    story.append(Paragraph("Phase 6 — ship the improvement", s["h3"]))
    story.append(
        bullets(
            [
                "Update docs/DATA_AND_ML.md §18.1 with the new timestamped JSON only.",
                "Keep old evaluation files. Never overwrite history silently.",
                "Merge to main only when tests + evaluate.py have been run and the team agrees the trade-off is honest.",
                "Tag later as v0.2.0 Improved detection — not before.",
            ],
            s,
        )
    )
    story.append(Paragraph("21.4 What we will not do to “look more accurate”", s["h2"]))
    story.append(
        bullets(
            [
                "Hard-code the injected label as the predicted type.",
                "Delete frozen prefix rows from the label file.",
                "Raise Isolation Forest floor until FAR is 0 and recall dies.",
                "Quote a number from memory or from ChatGPT.",
                "Train Isolation Forest on the injected (labelled) file — that leaks the answer.",
            ],
            s,
        )
    )

    # 22
    story.append(Paragraph("22. How to put the website live (free platforms)", s["h1"]))
    story.append(
        Paragraph(
            "v0.1.0 is a <b>local laptop demo</b>. Putting it on the internet is optional extra work. "
            "A public URL still serves <b>synthetic</b> data. It does not become an official IMD live "
            "system. There is <b>no login</b>, so anyone with the link can POST observations. Treat a "
            "public deploy as a demo showcase, not a production weather service.",
            s["body"],
        )
    )
    story.append(Paragraph("22.1 What “live” can mean (pick one)", s["h2"]))
    story.append(
        table(
            ["Level", "What the audience sees", "Effort"],
            [
                [
                    "A. Laptop live demo (current)",
                    "http://localhost:5173 while uvicorn runs. Best for SIH/viva.",
                    "Already done",
                ],
                [
                    "B. Public frontend + public API (free PaaS)",
                    "Anyone opens your Vercel/Netlify URL; it talks to a Render/Railway API",
                    "Half a day if accounts work",
                ],
                [
                    "C. Same Wi-Fi only",
                    "Friends on your LAN: uvicorn --host 0.0.0.0 and http://YOUR-LAN-IP:5173",
                    "15 minutes; firewall may block",
                ],
                [
                    "D. Real AWS stream",
                    "Needs a real station API, license, adapters — NOT PROVIDED by the PS",
                    "Future / not in v0.1.0",
                ],
            ],
            s,
            col_widths=[48 * mm, 80 * mm, 46 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("22.2 Free platforms that fit this stack", s["h2"]))
    story.append(
        Paragraph(
            "Prices and free-tier rules change. Check the site before you promise a jury a URL. "
            "None of these is “official IMD hosting.”",
            s["body"],
        )
    )
    story.append(
        table(
            ["Part", "Free-friendly options", "Notes"],
            [
                [
                    "Frontend (React/Vite static files)",
                    "Vercel, Netlify, Cloudflare Pages, GitHub Pages",
                    "Build npm run build; set VITE_API_BASE to the public API. GitHub Pages needs a base path.",
                ],
                [
                    "Backend (FastAPI)",
                    "Render free Web Service, Railway trial, Fly.io allowance, Hugging Face Spaces (Docker)",
                    "Free tiers often sleep after idle; first request is slow. Need a start command.",
                ],
                [
                    "Database",
                    "SQLite file on the server disk, or free Postgres (Render/Neon/Supabase)",
                    "SQLite on free hosts is often wiped on restart. For a demo that is usually OK.",
                ],
                [
                    "Repo / CI",
                    "GitHub (already): github.com/mohitt38/SkyGuard-AI",
                    "Connect Vercel/Render to this repo. No secrets in the repo.",
                ],
                [
                    "Custom domain",
                    "Freenom is unreliable; use a cheap .in later or the free *.vercel.app / *.onrender.com name",
                    "Not required for SIH",
                ],
                [
                    "Not a good free fit",
                    "AWS/GCP/Azure “always free” is easy to bill by mistake; PythonAnywhere is awkward for Vite+WS",
                    "Skip unless someone on the team already knows them",
                ],
            ],
            s,
            col_widths=[40 * mm, 68 * mm, 66 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("22.3 Recommended free combo (simplest)", s["h2"]))
    story.append(
        Paragraph(
            "<b>Frontend on Vercel + backend on Render.</b> Both have a free hobby tier at the time of "
            "writing. Hugging Face Spaces with one Docker image is a good Plan B if you want a single URL.",
            s["body"],
        )
    )
    story.append(Paragraph("Step-by-step: backend on Render (free)", s["h3"]))
    story.append(
        bullets(
            [
                "Create a free account at https://render.com and connect GitHub repo mohitt38/SkyGuard-AI.",
                "New Web Service → this repo. Runtime: Python 3.13 if offered, else 3.12 (re-test; we verified 3.13.2 locally).",
                "Build command: pip install -e \".[dev]\"",
                "Start command: python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT",
                "Add env vars: SKYGUARD_CORS_ORIGINS=https://YOUR-FRONTEND.vercel.app (update after frontend exists).",
                "Deploy. You get https://something.onrender.com. Open /health — should say status ok.",
                "Optional: in the shell after first deploy, run the generate/inject/train/evaluate scripts so Isolation Forest exists. Free disks may reset; be ready to re-train.",
                "Free Render services spin down. The first hit after 15 minutes idle can take 30–60 seconds. Tell the jury that.",
            ],
            s,
        )
    )
    story.append(Paragraph("Step-by-step: frontend on Vercel (free)", s["h3"]))
    story.append(
        bullets(
            [
                "Account at https://vercel.com → Import GitHub repo. Root directory: frontend.",
                "Framework preset: Vite. Build: npm run build. Output: dist.",
                "Environment variable: VITE_API_BASE=https://something.onrender.com (no trailing slash).",
                "If the UI calls /api via a Vite proxy only in dev, you must use VITE_API_BASE in production so the browser hits Render, not Vercel.",
                "Deploy. You get https://skyguard-xxx.vercel.app.",
                "Go back to Render and set CORS to that exact Vercel origin (and localhost for your laptop).",
                "Open the Vercel URL. Live → Play saved series. Banner still must say Simulated Real-Time Stream.",
            ],
            s,
        )
    )
    story.append(Paragraph("Plan B — one box on Hugging Face Spaces", s["h3"]))
    story.append(
        bullets(
            [
                "Create a free Space (Docker). Dockerfile: install Python + Node, pip install, npm build, serve FastAPI, and mount the Vite dist from FastAPI static files.",
                "This is extra engineering (not in the repo today). Only do it if you want a single URL.",
                "Still synthetic. Still no IMD feed.",
            ],
            s,
        )
    )
    story.append(Paragraph("Plan C — same room / college LAN (no public internet)", s["h3"]))
    story.append(
        code_block(
            """
REM Terminal A
.venv\\Scripts\\activate
python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000

REM Terminal B  (set VITE_API_BASE=http://YOUR-LAN-IP:8000 in frontend/.env)
cd frontend
npm run dev -- --host
            """,
            s,
        )
    )
    story.append(
        Paragraph(
            "Find YOUR-LAN-IP with ipconfig (IPv4). Classmates open http://YOUR-LAN-IP:5173. "
            "Windows Firewall may ask to allow Python and Node.",
            s["body"],
        )
    )
    story.append(Paragraph("22.4 Checklist before you share a public URL", s["h2"]))
    story.append(
        bullets(
            [
                "CORS matches the real frontend origin.",
                "VITE_API_BASE points at the real API (rebuild frontend after changing it).",
                "No .env with secrets committed. Put OPENWEATHER_API_KEY only in the host secret store.",
                "Evaluation page: either run evaluate on the server or accept an empty state.",
                "About page still says public city weather is not an IMD Automatic Weather Station.",
                "README or About page still says the labelled file is synthetic, not IMD production.",
                "You accept that anyone can POST junk observations (no auth).",
                "You accept free-tier sleep and possible SQLite reset.",
            ],
            s,
        )
    )
    story.append(Paragraph("22.5 What going live does not give you", s["h2"]))
    story.append(
        bullets(
            [
                "It does not connect official IMD stations.",
                "It does not add ESP32.",
                "It does not raise F1.",
                "It does not make confidence a probability.",
                "It does not replace the laptop demo for viva if the free host is asleep.",
            ],
            s,
        )
    )
    story.append(Paragraph("22.6 What is live now (Oct 2026)", s["h2"]))
    story.append(
        Paragraph(
            "The team public demo is one Vercel project, not Vercel-UI + Render-API. "
            "The browser talks to FastAPI on the <b>same origin</b> so /health and /api/v1 return JSON, not the HTML app.",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Public URL: https://skyguardai-live.vercel.app (single public site).",
                "Repo: https://github.com/mohitt38/SkyGuard-AI  ·  Vercel project root is the repo root (not frontend/).",
                "Entry: api/index.py exports the FastAPI app. vercel.json rewrites /health and /api/v1/* to that function, then SPA routes to index.html.",
                "OPENWEATHER_API_KEY is a Vercel secret (Production / Preview / Development). Never commit .env.",
                "SQLite is sqlite:////tmp/skyguard.sqlite — rows can disappear after a cold start. Isolation Forest is usually not loaded (no sklearn artifact on this host). WebSocket live stream is not reliable on serverless.",
                "Desktop and phone layouts are both supported. Hard-refresh if an old CSS cache still shows overlapping filters or a 40 px cropped logo.",
            ],
            s,
        )
    )

    # 24
    story.append(Paragraph("24. Live city weather (OpenWeather + location)", s["h1"]))
    story.append(
        Paragraph(
            "After v0.1.0 the dashboard can show <b>current city weather for the browser’s location</b>. "
            "This is a software-only live path. It does <b>not</b> connect an IMD Automatic Weather Station "
            "and it does <b>not</b> require an ESP32.",
            s["body"],
        )
    )
    story.append(Paragraph("24.1 What the teammate must set", s["h2"]))
    story.append(
        bullets(
            [
                "Copy .env.example to .env (never commit .env).",
                "Set OPENWEATHER_API_KEY= (32-character OpenWeather key). Do not put it on OPENAI_API_KEY.",
                "Restart uvicorn after changing .env.",
                "Frontend on http://127.0.0.1:5173 (or HTTPS). Browser geolocation needs a secure origin.",
            ],
            s,
        )
    )
    story.append(Paragraph("24.2 What happens when you click Get city weather", s["h2"]))
    story.append(
        bullets(
            [
                "The browser asks for the current latitude and longitude.",
                "POST /api/v1/weather/live sends those coordinates to the backend.",
                "OpenWeather Current Weather supplies T, P, RH for that point.",
                "Open-Meteo supplies ~14 days of hourly data (pressure_msl) and four nearby points.",
                "The row is stored as LIVE_&lt;CITY&gt; (example: LIVE_UDAIPUR) and broadcast on the WebSocket.",
                "The UI writes skyguard.liveStation in localStorage so Home, Alerts, and Health follow that place.",
            ],
            s,
        )
    )
    story.append(Paragraph("24.3 Why there is often no alert", s["h2"]))
    story.append(
        Paragraph(
            "Public city weather is already cleaned and changes slowly. Detectors look for spikes, frozen "
            "values, missing fields, inconsistent T/P/RH, an isolated neighbour jump, or a large hour-of-day "
            "departure. A flat 24-hour chart on a healthy feed is the correct result, not a bug.",
            s["body"],
        )
    )
    story.append(Paragraph("24.4 Show sample fault", s["h2"]))
    story.append(
        Paragraph(
            "Live → Show sample fault posts one demonstration row on station DEMO_FAULT "
            "(55.4 °C, 978 hPa, 97% RH) with typical neighbour and hourly context so spatial/seasonal "
            "layers have something to compare. It is <b>not</b> city weather and not an official IMD example "
            "stream. Use it when you need to walk an alert in a viva. Play saved series still plays the full "
            "labelled synthetic file. Stop ends it.",
            s["body"],
        )
    )
    story.append(Paragraph("24.5 Honest completeness", s["h2"]))
    story.append(
        bullets(
            [
                "Software MVP with live public weather: yes.",
                "Official IMD AWS / licensed station dump: no.",
                "On-site sensor or ESP32: no. The ingest API can accept one later.",
                "30-year climate normal: no (about 14 days of hourly public data).",
                "True maintenance forecast / failure date: no (24-hour analytical health score).",
            ],
            s,
        )
    )
    story.append(
        code_block(
            """
# backend (repo root) — this clone’s Vite proxy talks to 8001
.venv\\Scripts\\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8001 --reload

# frontend
cd frontend
npm run dev

# UI
http://127.0.0.1:5173/live  →  Get city weather
            """,
            s,
        )
    )

    # 25
    story.append(Paragraph("25. Dashboard brand and layout (logo, light UI)", s["h1"]))
    story.append(
        Paragraph(
            "The live website is a light-theme product UI. Do not put SIH 2026, PS 26073, student-demo, "
            "or “IMD official” copy on the dashboard. That language belongs in this handbook and in viva "
            "speech, not on screen.",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Logo: frontend/public/skyguard-logo-tight.png in the header (full original lockup, about 56–62 px tall) plus the words SkyGuard AI in Sora. Favicon still uses skyguard-logo.png. Do not crop to a circle-only mark.",
                "Top bar: UTC clock, API Online/Offline, data-source badge (City weather / Sample fault / Replay / No data). Header is sticky so the first card never sits under the tabs.",
                "Light sky wash behind the pages (sun + soft cloud). Cards stay white. Prefer-reduced-motion turns extra motion off.",
                "Primary nav (one top row): Home, Live, Alerts, Health, Scores, How it works. On a phone the same row scrolls sideways; buttons stay compact, no overlap.",
                "Health route is /sensor-health. /health is the API liveness JSON. The Health button label is Update (not Get new reading).",
                "T/P/RH strip shows a display name (Udaipur, not only LIVE_UDAIPUR) and last-update age.",
                "Alerts filters are compact; Apply / All stations sit on the next row. Click a table row to open evidence.",
                "Alert words on screen are plain English: Sudden jump, Stuck reading, Missing data; Mild / Watch / Serious / Urgent.",
                "Isolation Forest is a footnote when not trained — not a hero tile. Scores empty state: hold-out not run on this host.",
                "Do not put SIH / PS 26073 / “IMD official” on the dashboard.",
            ],
            s,
        )
    )
    story.append(
        Paragraph(
            "If a teammate replaces the logo, overwrite frontend/public/skyguard-logo.png with a transparent PNG "
            "and hard-refresh the browser. Do not put a black rectangle behind it.",
            s["body"],
        )
    )

    story.append(Paragraph("26. What changed for the public site (Vercel, mobile, showcase)", s["h1"]))
    story.append(
        Paragraph(
            "Share this section with Vandita and Sakina so they know what is already on main and on the live URL.",
            s["body"],
        )
    )
    story.append(
        table(
            ["Change", "What it means for a demo"],
            [
                [
                    "Same-origin API on Vercel",
                    "Home no longer dies with Unexpected token '<' / doctype. /health is JSON.",
                ],
                [
                    "OpenWeather key on Vercel",
                    "Get city weather works on the public HTTPS URL. Key is a secret, not in git.",
                ],
                [
                    "Phone layout",
                    "One top tab row that scrolls. Live buttons stay one size. No shuffled bottom nav.",
                ],
                [
                    "Ops chrome + sky",
                    "Light sky behind a weather desk. Original logo + Sora wordmark. Still light theme.",
                ],
                [
                    "Alert raised banner",
                    "After Show sample fault, the detection strip sits above the charts. Then walk evidence.",
                ],
                [
                    "Honest limits on Vercel",
                    "SQLite can reset; Isolation Forest often not loaded; WebSocket may idle. Laptop demo is still the backup.",
                ],
                [
                    "Public domain",
                    "https://skyguardai-live.vercel.app is attached to the skyguardai-live project (not the old skyguard-ai / orcin-five site).",
                ],
            ],
            s,
            col_widths=[52 * mm, 122 * mm],
        )
    )
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "<b>Viva showcase (do this, in this order):</b> open the public URL on a laptop or phone → "
            "Live → Show sample fault → point at Alert raised → Alerts → Apply. "
            "Say the 55.4 °C row is a demonstration, not city weather. Get city weather only to show a healthy city feed.",
            s["callout"],
        )
    )

    # 23
    story.append(Paragraph("23. Where to read more", s["h1"]))
    story.append(
        Paragraph(
            "This PDF is a teammate handbook. The repository remains the source of running code. "
            "If this file and CONTEXT.md ever disagree, update CONTEXT.md first, then this handbook.",
            s["body"],
        )
    )
    story.append(
        bullets(
            [
                "Clone / browse: https://github.com/mohitt38/SkyGuard-AI",
                "Decisions log: docs/CONTEXT.md section 16 (D-001 … D-017)",
                "Feature math: docs/DATA_AND_ML.md",
                "Setup details: docs/SETUP_AND_RUN.md",
                "Viva script: docs/PRESENTATION_GUIDE.md",
            ],
            s,
        )
    )
    story.append(Spacer(1, 4 * mm))
    story.append(
        Paragraph(
            "<b>Shared one-minute pitch:</b> Automatic Weather Stations can spike, freeze, drop packets, "
            "or report internally inconsistent T/P/RH. For SIH 2026 PS 26073 we built SkyGuard AI: a "
            "local explainable system that checks each observation with rules, robust statistics, a "
            "published dew-point check, joint T/P/RH consistency, and Isolation Forest. It shows a "
            "probable type, severity, a 0–100 Anomaly Confidence Score (not a probability), evidence, "
            "optional estimated values, and a sensor-health trend. We demo it on reproducible synthetic "
            "streams labelled as synthetic — we are not claiming an official IMD live feed.",
            s["callout"],
        )
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=14 * mm,
        title="SkyGuard AI — Team Handbook (live weather + branded UI)",
        author="Mohit, Vandita, Sakina",
        subject="SIH 2026 PS 26073 teammate onboarding and project reference",
    )
    doc.build(story, onFirstPage=cover_footer, onLaterPages=footer)
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
