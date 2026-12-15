#!/usr/bin/env python3
"""
Hotel Bookings Intelligence Dashboard (Premium PyQt GUI)
---------------------------------------------------------
Presentation-ready dashboard connected to the project's business-question scripts.

- Auto-discovers questions from questions/q*.py (Q01-Q17, future Q18+ ready)
- Shows chart outputs from charts/
- Runs/regenerates any question (or all) using the project scripts
- Reads real KPIs from the cleaned dataset

Run:
    cd /home/shadowcipher/Downloads/bussiness
    python3 gui.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

from PyQt5.QtCore import (
    Qt, QSize, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QRect, QTimer
)
from PyQt5.QtGui import (
    QColor, QFont, QIcon, QPainter, QPixmap, QLinearGradient, QPen, QBrush, QPalette, QCursor
)
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton, QHBoxLayout, QVBoxLayout,
    QGridLayout, QScrollArea, QSizePolicy, QDialog, QTextEdit, QGraphicsDropShadowEffect,
    QProgressBar, QMessageBox, QSplitter, QSpacerItem, QLineEdit, QComboBox, QFileDialog
)

BASE_DIR = Path(__file__).resolve().parent
QUESTIONS_DIR = BASE_DIR / "questions"
CHARTS_DIR = BASE_DIR / "charts"
DATA_CSV = BASE_DIR / "data" / "hotel_bookings_clean.csv"
RAW_CSV = BASE_DIR / "data" / "hotel_bookings.csv"

# ----------------------------- Branding / Presentation -----------------------------
# Edit these for your presentation (team/course/professor).
BRANDING = {
    "app_name": "HOTELIQ",
    "app_subtitle": "Bookings Intelligence Dashboard",
    "project_title": "Hotel Bookings Analysis Project",
    "course": "Business Analytics",
    "team": "Hotel Bookings Team",
    "members": "منار السيد احمد بيومي • فاطمة محمود جابر أمين • ميادة نصر منصور فرج • نورين علي محمد احمد • ميجان محب سوس فلتس • نورالله ياسر راغب بيومي",
    "presented_to": "Eng. Tasneem Mohamed",
}

EXECUTIVE_SUMMARY = [
    ("Cancellation pressure is material", "Overall cancellation rate is 27.5% (24,008 / 87,228 cleaned bookings). City Hotel cancels more (30.1%) than Resort Hotel (23.5%)."),
    ("Lead time & deposit policy drive risk", "Cancellation rises from 8.4% (0–7 days lead time) to 40.8% (365+ days). Non-Refund deposits show 94.7% cancellation (small segment) vs ~26.7% for No Deposit."),
    ("Revenue is seasonal and concentrated", "Realized revenue peaks in August (4.61M) and is highest in 2016 (10.38M). Online TA is the top segment by revenue (12.97M) and ADR (118.30)."),
    ("Demand is geographically concentrated", "Portugal leads volume (27,354 bookings, 31.4%) and realized revenue (4.85M). The top 10 countries cover 82.1% of known-country bookings."),
    ("Operational signals matter", "Guests with previous cancellations cancel again at 68.0% vs 26.7%. More special requests correlate with lower cancellation (33.3% → 5.6%) and higher ADR."),
]

INSIGHTS = {
    1: {"headline": "City Hotel has a higher cancellation rate than Resort Hotel.", "bullets": [
        "City Hotel: 30.10% cancellation (16,034 of 53,273).", 
        "Resort Hotel: 23.48% cancellation (7,974 of 33,955).", 
        "Overall cancellation rate across cleaned data is 27.52%."]},
    2: {"headline": "Longer lead time strongly increases cancellation probability.", "bullets": [
        "0–7 days lead time: 8.42% cancellation (lowest).", 
        "91–180 days: 35.01%; 181–365 days: 39.69%; 365+ days: 40.78%.", 
        "Bookings made far in advance carry materially higher cancellation risk."]},
    3: {"headline": "Non-Refund deposits show the highest cancellation rate (small segment).", "bullets": [
        "Non Refund: 94.70% cancellation (982/1,037 bookings).", 
        "No Deposit: 26.72% (23,000/86,084) — the bulk of bookings.", 
        "Refundable: 24.30% (26/107), but sample size is small."]},
    4: {"headline": "Online TA and TA/TO channels show the highest meaningful cancellation rates.", "bullets": [
        "Market segment: Online TA 35.38% (highest major segment), Groups 27.07%.", 
        "Distribution channel: TA/TO 31.00% (largest channel) vs Direct 14.85% / Corporate 12.76%.", 
        "'Undefined' appears highest but represents very few/ambiguous records."]},
    5: {"headline": "Guests with previous cancellations are much more likely to cancel again.", "bullets": [
        "Canceled before: 68.00% cancellation rate.", 
        "Never canceled before: 26.73% cancellation rate.", 
        "Prior cancellation history is a strong risk signal."]},
    6: {"headline": "City Hotel has higher average ADR; Resort Hotel is more seasonal.", "bullets": [
        "Average ADR: City Hotel 111.17 vs Resort Hotel 99.06.", 
        "Resort peaks in August (187.57) and July (156.17), with low winter rates (Jan 49.18).", 
        "City ADR is steadier, peaking around May (128.06) / August (125.15)."]},
    7: {"headline": "Realized revenue peaks in summer and was highest in 2016.", "bullets": [
        "Top revenue month: August (4.61M realized). Strong season: Jun–Aug.", 
        "Yearly realized revenue: 2015 = 3.76M, 2016 = 10.38M (highest), 2017 = 8.82M.", 
        "2017 appears lower partly due to dataset coverage (not a full-year comparison)."]},
    8: {"headline": "Room type H has the highest average ADR.", "bullets": [
        "Highest ADR: H (188.76), then G (176.90), F (168.45), C (160.74).", 
        "Lower ADR room types include A (92.37) and B (90.59).", 
        "Premium room categories command substantially higher daily rates."]},
    9: {"headline": "Cancellations represent a major revenue loss (33.3% of potential).", "bullets": [
        "Estimated lost revenue (canceled): 11.48M.", 
        "Realized revenue (not canceled): 22.97M.", 
        "Lost share of potential revenue: 33.32%."]},
    10: {"headline": "Online TA generates the most revenue and also the highest ADR.", "bullets": [
        "Highest realized revenue: Online TA (12.97M), then Offline TA/TO (4.60M), Direct (3.93M).", 
        "Highest average ADR: Online TA (118.30), Direct (116.78).", 
        "Online TA is the key commercial segment by both volume/value and price."]},
    11: {"headline": "Both hotels peak in warm months, but with different peak timing.", "bullets": [
        "City Hotel peak: May, April, June. Low: December, November, January.", 
        "Resort Hotel peak: August, May, July. Low: December, November, January.", 
        "Resort seasonality is stronger (summer leisure peak), while City is more spring/summer steady."]},
    12: {"headline": "Bookings grew sharply to 2016, then declined in 2017 (partial coverage).", "bullets": [
        "Total bookings: 2015 = 13,284, 2016 = 42,312, 2017 = 31,632.", 
        "July+August (fair YoY comparison): 2015 = 4,119, 2016 = 8,257, 2017 = 8,909.", 
        "July+August cancellation rate increased from 26.29% (2015) to 35.97% (2017)."]},
    13: {"headline": "Arrivals peak around mid-year weeks and start of month; Mondays are busiest.", "bullets": [
        "Busiest weeks (avg daily arrivals): Week 20 (140.3), Week 15/17 (140.0). Quietest: Week 50 (58.1).", 
        "Busiest days of month (avg): 2nd/17th (116.0), then 30th/26th/29th (~115.2).", 
        "By weekday: Monday highest (125.2), Friday/Saturday also strong; Tuesday/Wednesday lowest."]},
    14: {"headline": "Portugal dominates booking volume; Spain has the highest ADR among top 10.", "bullets": [
        "Top country: Portugal (27,354 bookings, 31.36%, 4.85M realized revenue).", 
        "UK/France/Spain/Germany follow in volume; Spain has highest ADR among top 10 (122.41).", 
        "Top 10 countries account for 82.1% of bookings with known country."]},
    15: {"headline": "Room reassignment is uncommon and reassigned bookings cancel far less.", "bullets": [
        "Room type changed in 14.89% of bookings (12,989) vs same room 85.11% (74,239).", 
        "Cancellation rate: Different room 4.74% vs Same room 31.51%.", 
        "Interpretation: guests who actually receive/stay (including upgrades/reassignments) are much less likely to cancel."]},
    15: {"headline": "Contract guests stay longest; average stay is 2–3 nights for most types.", "bullets": [
        "Average length of stay by hotel and customer type (nights, actual stays).",
        "Contract guests stay longest (esp. Resort ~8.57 nights); Transient/Party stay shortest.",
        "Shorter stays drive higher room turnover and repeat booking opportunities."]},
    16: {"headline": "About 4 in 10 bookings are families, with Resort Hotel attracting more families.", "bullets": [
        "Overall family bookings share (see chart).",
        "Resort Hotel draws a larger family share than City Hotel.",
        "Most family bookings travel with children rather than babies."]},
    17: {"headline": "Repeated guests cancel far less, but stay shorter and spend less per stay than new guests.", "bullets": [
        "Cancellation rate: Repeated 7.73% vs New 28.32% (repeated guests are far more stable).",
        "Repeated guests stay fewer nights (2.04 vs 3.59) and have lower ADR/revenue per stay.",
        "Loyalty reduces cancellation risk even though per-stay value is lower."]},
    18: {"headline": "Room reassignment is uncommon and reassigned bookings cancel far less.", "bullets": [
        "Room type changed in 14.89% of bookings (12,989) vs same room 85.11% (74,239).",
        "Cancellation rate: Different room 4.74% vs Same room 31.51%.",
        "Interpretation: guests who actually receive/stay (including upgrades/reassignments) are much less likely to cancel."]},
    19: {"headline": "More special requests and booking changes are associated with lower cancellation.", "bullets": [
        "Special requests vs cancellation: 0 requests = 33.25%, 1 = 22.44%, 2 = 21.32%, 5 = 5.56%.", 
        "More special requests also correlate with higher ADR (99.77 at 0 to 131.09 at 4).", 
        "Booking changes show lower cancellation for changed bookings (e.g., 1 change = 13.87%) than no changes (30.18%)."]},
    20: {"headline": "A few high-volume agents show very high cancellation rates; company data is sparse.", "bullets": [
        "Top-risk high-volume agents (>=100 bookings): Agent 9 (40.12%, 28,721 bookings), Agent 240 (37.95%, 13,028).", 
        "Company field is missing/0 for 94.0% of cleaned rows, so company conclusions are limited.", 
        "Among recorded companies (>=100 bookings), Company 153 has highest cancellation (20.49%)."]},
}

# ----------------------------- Palette / Theme -----------------------------
BG = "#0A101E"
BG2 = "#0E1628"
SURFACE = "#141D31"
SURFACE2 = "#18243B"
SURFACE3 = "#1D2B45"
BORDER = "#263650"
BORDER2 = "#35507A"
TEXT = "#F2F6FC"
MUTED = "#98A8C2"
MUTED2 = "#7E90AC"
ACCENT = "#6C7CFF"      # indigo
ACCENT2 = "#8B5CF6"     # violet
CYAN = "#35D0E8"
GREEN = "#34D399"
AMBER = "#F6C76E"
RED = "#F87171"
PINK = "#F472B6"

CATEGORY = {
    "Cancellations": {"color": "#F87171", "soft": "#3A2028", "icon": "●"},
    "Revenue": {"color": "#34D399", "soft": "#17362D", "icon": "●"},
    "Pricing & ADR": {"color": "#60A5FA", "soft": "#1A2D45", "icon": "●"},
    "Demand & Seasonality": {"color": "#F6C76E", "soft": "#3A321D", "icon": "●"},
    "Markets": {"color": "#C084FC", "soft": "#2F2245", "icon": "●"},
    "Insights": {"color": "#35D0E8", "soft": "#17343C", "icon": "●"},
}


def category_for(num: int, title: str) -> str:
    t = (title or "").lower()
    if num in (1, 2, 3, 4, 5, 17) or "cancel" in t:
        return "Cancellations"
    if num in (7, 9) or "revenue" in t or "lost" in t:
        return "Revenue"
    if num in (6, 8, 10) or "adr" in t or "price" in t:
        return "Pricing & ADR"
    if num in (11, 12, 13, 15) or "season" in t or "trend" in t or "arrival" in t or "stay" in t:
        return "Demand & Seasonality"
    if num in (14,) or "countr" in t or "market" in t:
        return "Markets"
    return "Insights"


# ----------------------------- Helpers -----------------------------

def find_charts(qnum: int, stem: str) -> list[Path]:
    found: list[Path] = []
    for pat in (f"q{qnum:02d}_*.png", f"q{qnum:02d}_*.jpg", f"q{qnum:02d}_*.jpeg"):
        found.extend(sorted(CHARTS_DIR.glob(pat)))
    out, seen = [], set()
    for p in found:
        if p.exists() and p.name not in seen:
            out.append(p)
            seen.add(p.name)
    if not out:
        for ext in (".png", ".jpg", ".jpeg"):
            p = CHARTS_DIR / f"{stem}{ext}"
            if p.exists():
                out.append(p)
    return out


def parse_header(path: Path) -> tuple[str, str]:
    title, desc = "", ""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return title, desc
    doc = ""
    for quote in ('"""', "'''"):
        if quote in text:
            s = text.find(quote) + 3
            e = text.find(quote, s)
            if e != -1:
                doc = text[s:e].strip()
                break
    if not doc:
        lines = [l.strip().lstrip("# ").strip() for l in text.splitlines()[:8] if l.strip().startswith("#")]
        return (lines[0] if lines else ""), "\n".join(lines)
    lines = [l.rstrip() for l in doc.splitlines()]
    for i, line in enumerate(lines):
        if line.strip():
            title = line.strip()
            desc = "\n".join([l.strip() for l in lines[i+1:] if l.strip()])
            break
    return title, desc


def friendly_title(q: dict) -> str:
    t = (q.get("title") or "").strip()
    for p in (f"Q{q['num']:02d}:", f"Q{q['num']}:"):
        if t.lower().startswith(p.lower()):
            t = t[len(p):].strip()
    if t.upper().startswith(f"Q{q['num']:02d}"):
        t = t[len(f"Q{q['num']:02d}"):].lstrip(": ").strip()
    return t or q["id"].replace("_", " ").title()


def discover_questions() -> list[dict]:
    items = []
    for path in sorted(QUESTIONS_DIR.glob("q*.py")):
        stem = path.stem
        digits = ""
        for ch in stem[1:]:
            if ch.isdigit():
                digits += ch
            else:
                break
        num = int(digits) if digits else 999
        title, desc = parse_header(path)
        charts = find_charts(num, stem)
        q = {"num": num, "id": stem, "path": path, "title": title, "desc": desc, "charts": charts}
        q["display_title"] = friendly_title(q)
        q["category"] = category_for(num, q["display_title"])
        items.append(q)
    items.sort(key=lambda x: (x["num"], x["id"]))
    return items


def format_money(v: float) -> str:
    try:
        v = float(v)
    except Exception:
        return "—"
    if abs(v) >= 1_000_000:
        return f"{v/1_000_000:.2f}M"
    if abs(v) >= 1_000:
        return f"{v/1_000:.1f}K"
    return f"{v:,.0f}"


def load_kpis() -> dict:
    k = {"total": "87,228", "cancel": "27.5%", "revenue": "22.97M", "lost": "11.48M", "adr": "106.46", "top_country": "Portugal"}
    try:
        src = DATA_CSV if DATA_CSV.exists() else RAW_CSV
        if not src.exists():
            return k
        df = pd.read_csv(src)
        if "booking_revenue" not in df.columns:
            df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
            df = df.drop_duplicates()
            for c in ("children", "agent", "company"):
                if c in df.columns:
                    df[c] = df[c].fillna(0)
            df["children"] = df["children"].fillna(0)
            df["country"] = df["country"].fillna("Unknown")
            df["agent"] = df["agent"].fillna(0)
            df["company"] = df["company"].fillna(0)
            df = df[(df["adr"] >= 0) & (df["adr"] < 1000)]
            df = df[(df.get("adults", 0) + df.get("children", 0) + df.get("babies", 0)) > 0]
            df["total_nights"] = df.get("stays_in_weekend_nights", 0) + df.get("stays_in_week_nights", 0)
            df["booking_revenue"] = df["adr"] * df["total_nights"]
            import numpy as np
            df["realized_revenue"] = np.where(df["is_canceled"] == 0, df["booking_revenue"], 0)
            df["lost_revenue"] = np.where(df["is_canceled"] == 1, df["booking_revenue"], 0)
        total = len(df)
        cancel = df["is_canceled"].mean() * 100
        realized = df["realized_revenue"].sum() if "realized_revenue" in df.columns else 0
        lost = df["lost_revenue"].sum() if "lost_revenue" in df.columns else 0
        adr = df["adr"].mean() if "adr" in df.columns else 0
        top = "—"
        if "country" in df.columns:
            vc = df[df["country"].astype(str) != "Unknown"]["country"].value_counts()
            if len(vc):
                top = str(vc.index[0])
        k.update({"total": f"{total:,}", "cancel": f"{cancel:.1f}%", "revenue": format_money(realized), "lost": format_money(lost), "adr": f"{adr:.2f}", "top_country": top})
    except Exception:
        pass
    return k


def add_shadow(widget, blur=28, y=8, alpha=70):
    eff = QGraphicsDropShadowEffect(widget)
    eff.setBlurRadius(blur)
    eff.setXOffset(0)
    eff.setYOffset(y)
    eff.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(eff)
    return eff


# ----------------------------- Workers -----------------------------

class RunWorker(QThread):
    finished_sig = pyqtSignal(dict, int, str)

    def __init__(self, question: dict):
        super().__init__()
        self.question = question

    def run(self):
        q = self.question
        try:
            env = os.environ.copy()
            env.setdefault("MPLBACKEND", "Agg")
            proc = subprocess.run(
                [sys.executable, str(q["path"])],
                cwd=str(q["path"].parent),
                capture_output=True, text=True, env=env, timeout=300,
            )
            out = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
            code = proc.returncode
        except Exception as e:
            out = f"Error: {e}"
            code = -1
        self.finished_sig.emit(q, code, out)


class KpiWorker(QThread):
    loaded = pyqtSignal(dict)

    def run(self):
        self.loaded.emit(load_kpis())

# ----------------------------- Widgets -----------------------------

class SidebarButton(QPushButton):
    def __init__(self, text, icon_text="", badge="", active=False, parent=None):
        super().__init__(parent)
        self._active = active
        self._icon_text = icon_text
        self._badge = badge
        self._label = text
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setMinimumHeight(44)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._apply()

    def setActive(self, active: bool):
        self._active = active
        self._apply()

    def _apply(self):
        bg = "rgba(108,124,255,0.16)" if self._active else "transparent"
        border = "rgba(108,124,255,0.45)" if self._active else "transparent"
        color = TEXT if self._active else MUTED
        weight = 700 if self._active else 500
        self.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                border: 1px solid {border};
                border-radius: 10px;
                color: {color};
                text-align: left;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: {weight};
            }}
            QPushButton:hover {{
                background: rgba(255,255,255,0.05);
                color: {TEXT};
                border: 1px solid rgba(255,255,255,0.06);
            }}
        """)
        label = f"  {self._icon_text}    {self._label}" if self._icon_text else f"  {self._label}"
        if self._badge:
            # simple spacing trick for badge look in text
            self.setText(label)
        else:
            self.setText(label)


class QuestionCard(QFrame):
    clicked = pyqtSignal(dict)

    def __init__(self, q: dict, parent=None):
        super().__init__(parent)
        self.q = q
        self._active = False
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setObjectName("QuestionCard")
        self.setMinimumHeight(86)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(8)
        num = QLabel(f"Q{q['num']:02d}")
        num.setStyleSheet(f"color: {ACCENT}; font-size: 11px; font-weight: 800; letter-spacing: 1px;")
        top.addWidget(num)

        cat = q.get("category", "Insights")
        meta = CATEGORY.get(cat, CATEGORY["Insights"])
        pill = QLabel(cat.upper())
        pill.setStyleSheet(f"""
            color: {meta['color']};
            background: {meta['soft']};
            border: 1px solid rgba(255,255,255,0.04);
            border-radius: 9px;
            padding: 3px 8px;
            font-size: 9px;
            font-weight: 700;
        """)
        top.addWidget(pill, 0, Qt.AlignLeft)
        top.addStretch()

        self.dot = QLabel("●" if q.get("charts") else "○")
        self.dot.setStyleSheet(f"color: {GREEN if q.get('charts') else MUTED2}; font-size: 10px;")
        top.addWidget(self.dot)
        lay.addLayout(top)

        title = QLabel(q.get("display_title", ""))
        title.setWordWrap(True)
        title.setStyleSheet(f"color: {TEXT}; font-size: 12px; font-weight: 600; line-height: 1.3;")
        lay.addWidget(title)

        self._apply()

    def refresh_dot(self):
        has = bool(find_charts(self.q["num"], self.q["id"]))
        self.dot.setText("●" if has else "○")
        self.dot.setStyleSheet(f"color: {GREEN if has else MUTED2}; font-size: 10px;")

    def setActive(self, active: bool):
        self._active = active
        self._apply()

    def _apply(self):
        if self._active:
            self.setStyleSheet(f"""
                QFrame#QuestionCard {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(108,124,255,0.20), stop:1 rgba(139,92,246,0.10));
                    border: 1px solid rgba(108,124,255,0.55);
                    border-radius: 14px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QFrame#QuestionCard {{
                    background: {SURFACE};
                    border: 1px solid {BORDER};
                    border-radius: 14px;
                }}
                QFrame#QuestionCard:hover {{
                    background: {SURFACE2};
                    border: 1px solid {BORDER2};
                }}
            """)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.q)
        super().mousePressEvent(event)


class KpiCard(QFrame):
    def __init__(self, label, value, hint, color, icon="◆", parent=None):
        super().__init__(parent)
        self.setObjectName("KpiCard")
        self.setMinimumHeight(138)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setStyleSheet(f"""
            QFrame#KpiCard {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {SURFACE2}, stop:1 {SURFACE});
                border: 1px solid {BORDER};
                border-radius: 18px;
            }}
        """)
        add_shadow(self, blur=30, y=10, alpha=55)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(8)
        lbl = QLabel(label.upper())
        lbl.setStyleSheet(f"color: {MUTED}; font-size: 10px; font-weight: 800; letter-spacing: 1.4px;")
        top.addWidget(lbl)
        top.addStretch()
        icon_lbl = QLabel(icon)
        icon_lbl.setFixedSize(32, 32)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet(f"""
            background: {color}22;
            color: {color};
            border: 1px solid {color}44;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 700;
        """)
        top.addWidget(icon_lbl)
        root.addLayout(top)

        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet(f"color: {TEXT}; font-size: 32px; font-weight: 800;")
        root.addWidget(self.value_lbl)

        hint_lbl = QLabel(hint)
        hint_lbl.setWordWrap(True)
        hint_lbl.setStyleSheet(f"color: {MUTED2}; font-size: 11px;")
        root.addWidget(hint_lbl)

        bar = QFrame()
        bar.setFixedHeight(3)
        bar.setStyleSheet(f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {color}, stop:1 transparent); border-radius: 1px;")
        root.addSpacing(4)
        root.addWidget(bar)

    def setValue(self, v: str):
        self.value_lbl.setText(v)


class ChartView(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._pixmap = None
        self._placeholder_title = "No chart selected"
        self._placeholder_sub = "Run the analysis to generate a chart."
        self.setMinimumSize(320, 280)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(f"""
            QFrame {{
                background: #FAFBFD;
                border: 1px solid #D9E2F0;
                border-radius: 16px;
            }}
        """)

    def setPixmapPath(self, path: Path | None, title="", sub=""):
        self._pixmap = QPixmap(str(path)) if path and Path(path).exists() else None
        self._placeholder_title = title or "No chart generated yet"
        self._placeholder_sub = sub or "Click “Run Analysis” to generate this visualization."
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        rect = self.rect().adjusted(14, 14, -14, -14)

        if self._pixmap and not self._pixmap.isNull():
            pm = self._pixmap
            scaled = pm.scaled(rect.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = rect.x() + (rect.width() - scaled.width()) // 2
            y = rect.y() + (rect.height() - scaled.height()) // 2
            p.drawPixmap(x, y, scaled)
        else:
            # placeholder
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#F1F5F9"))
            p.drawRoundedRect(rect, 12, 12)
            p.setPen(QColor("#64748B"))
            f = QFont("Segoe UI", 18, QFont.Bold)
            p.setFont(f)
            p.drawText(rect.adjusted(0, -20, 0, -20), Qt.AlignCenter, self._placeholder_title)
            p.setPen(QColor("#94A3B8"))
            f2 = QFont("Segoe UI", 10)
            p.setFont(f2)
            p.drawText(rect.adjusted(20, 30, -20, 0), Qt.AlignHCenter | Qt.AlignTop, self._placeholder_sub)
        p.end()

# ----------------------------- Main Window -----------------------------

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.questions = discover_questions()
        self.current_q = None
        self.current_chart_index = 0
        self.worker = None
        self.kpi_cards = {}
        self.nav_buttons = {}
        self.question_cards = {}

        self.setWindowTitle("HotelIQ — Hotel Bookings Intelligence Dashboard")
        self.resize(1680, 940)
        self.setMinimumSize(1320, 760)
        self.setStyleSheet(f"""
            QMainWindow, QWidget#Root {{
                background: {BG};
                color: {TEXT};
                font-family: 'Segoe UI', 'DejaVu Sans', 'Arial';
            }}
            QScrollArea {{
                border: none;
                background: transparent;
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 10px;
                margin: 4px 2px 4px 2px;
            }}
            QScrollBar::handle:vertical {{
                background: #344867;
                min-height: 30px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: #4A6692;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
            QTextEdit {{
                background: #0B1220;
                color: #D7E6FA;
                border: 1px solid {BORDER};
                border-radius: 12px;
                padding: 10px;
                font-family: 'Consolas', 'DejaVu Sans Mono', monospace;
                font-size: 11px;
            }}
            QProgressBar {{
                background: #121B2D;
                border: 1px solid {BORDER};
                border-radius: 6px;
                text-align: center;
                color: {MUTED};
                height: 12px;
            }}
            QProgressBar::chunk {{
                border-radius: 5px;
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT2});
            }}
        """)

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self._build_sidebar(root_layout)
        self._build_main(root_layout)
        self._show_overview()
        self._load_kpis_async()

    # ---------------- Sidebar ----------------
    def _build_sidebar(self, root_layout):
        side = QFrame()
        side.setFixedWidth(320)
        side.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #0F172A, stop:1 #0C1424);
                border-right: 1px solid {BORDER};
            }}
        """)
        root_layout.addWidget(side)

        lay = QVBoxLayout(side)
        lay.setContentsMargins(18, 20, 18, 18)
        lay.setSpacing(14)

        # Brand
        brand = QFrame()
        brand.setStyleSheet("background: transparent; border: none;")
        bl = QHBoxLayout(brand)
        bl.setContentsMargins(4, 4, 4, 4)
        bl.setSpacing(12)

        logo = QLabel("HQ")
        logo.setFixedSize(44, 44)
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {ACCENT}, stop:1 {ACCENT2});
            color: white;
            border-radius: 14px;
            font-size: 15px;
            font-weight: 900;
        """)
        bl.addWidget(logo)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(2)
        t1 = QLabel(BRANDING.get('app_name','HOTELIQ'))
        t1.setStyleSheet(f"color: {TEXT}; font-size: 20px; font-weight: 900; letter-spacing: 1px;")
        t2 = QLabel(BRANDING.get('app_subtitle','Bookings Intelligence Dashboard'))
        t2.setStyleSheet(f"color: {MUTED}; font-size: 10px;")
        brand_text.addWidget(t1)
        brand_text.addWidget(t2)
        bl.addLayout(brand_text)
        bl.addStretch()
        lay.addWidget(brand)

        # Project meta
        meta = QFrame()
        meta.setStyleSheet(f"background: rgba(255,255,255,0.03); border: 1px solid {BORDER}; border-radius: 12px;")
        ml = QVBoxLayout(meta)
        ml.setContentsMargins(12,10,12,10)
        ml.setSpacing(3)
        m1 = QLabel(BRANDING.get('project_title','Hotel Bookings Analysis Project'))
        m1.setWordWrap(True)
        m1.setStyleSheet(f"color: {TEXT}; font-size: 11px; font-weight: 700;")
        m2 = QLabel(BRANDING.get('course',''))
        m2.setWordWrap(True)
        m2.setStyleSheet(f"color: {MUTED}; font-size: 10px;")
        m3 = QLabel(f"Team: {BRANDING.get('team','')}")
        m3.setWordWrap(True)
        m3.setStyleSheet(f"color: {MUTED2}; font-size: 9px;")
        ml.addWidget(m1); ml.addWidget(m2); ml.addWidget(m3)
        lay.addWidget(meta)

        # Divider
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background: {BORDER}; border: none;")
        lay.addWidget(line)

        # Nav
        sec = QLabel("WORKSPACE")
        sec.setStyleSheet(f"color: {MUTED2}; font-size: 9px; font-weight: 800; letter-spacing: 1.6px; padding-left: 6px;")
        lay.addWidget(sec)

        self.btn_overview = SidebarButton("Executive Overview", "⌂")
        self.btn_overview.clicked.connect(self._show_overview)
        lay.addWidget(self.btn_overview)
        self.nav_buttons["overview"] = self.btn_overview

        # Questions section header
        qhead = QHBoxLayout()
        qsec = QLabel("BUSINESS QUESTIONS")
        qsec.setStyleSheet(f"color: {MUTED2}; font-size: 9px; font-weight: 800; letter-spacing: 1.6px; padding-left: 6px;")
        qhead.addWidget(qsec)
        qhead.addStretch()
        count = QLabel(str(len(self.questions)))
        count.setStyleSheet(f"color: #AAB8FF; background: rgba(108,124,255,0.16); border: 1px solid rgba(108,124,255,0.25); border-radius: 9px; padding: 2px 8px; font-size: 10px; font-weight: 700;")
        qhead.addWidget(count)
        lay.addLayout(qhead)

        # Search + filter
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search question...")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.textChanged.connect(self._filter_questions)
        self.search_box.setStyleSheet(f"""
            QLineEdit {{
                background: rgba(255,255,255,0.04);
                color: {TEXT};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 9px 12px;
                font-size: 11px;
            }}
            QLineEdit:focus {{ border: 1px solid {ACCENT}; background: rgba(108,124,255,0.08); }}
        """)
        lay.addWidget(self.search_box)

        self.filter_box = QComboBox()
        self.filter_box.addItems(["All Categories", "Cancellations", "Revenue", "Pricing & ADR", "Demand & Seasonality", "Markets", "Insights"])
        self.filter_box.currentTextChanged.connect(self._filter_questions)
        self.filter_box.setStyleSheet(f"""
            QComboBox {{
                background: rgba(255,255,255,0.04);
                color: {TEXT};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 11px;
            }}
            QComboBox:hover {{ border: 1px solid {BORDER2}; }}
            QComboBox::drop-down {{ border: none; width: 24px; }}
            QComboBox QAbstractItemView {{
                background: {SURFACE2}; color: {TEXT}; border: 1px solid {BORDER}; selection-background-color: {ACCENT};
            }}
        """)
        lay.addWidget(self.filter_box)

        # Scrollable question cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background: transparent; border: none;")
        lay.addWidget(scroll, 1)

        scroll_body = QWidget()
        scroll_body.setStyleSheet("background: transparent;")
        scroll.setWidget(scroll_body)
        self.cards_layout = QVBoxLayout(scroll_body)
        self.cards_layout.setContentsMargins(0, 0, 6, 0)
        self.cards_layout.setSpacing(8)

        for q in self.questions:
            card = QuestionCard(q)
            card.clicked.connect(self._show_question)
            self.cards_layout.addWidget(card)
            self.question_cards[q["id"]] = card
        self.cards_layout.addStretch()

        # Bottom dataset info
        info = QFrame()
        info.setStyleSheet(f"background: rgba(255,255,255,0.03); border: 1px solid {BORDER}; border-radius: 12px;")
        il = QVBoxLayout(info)
        il.setContentsMargins(14, 12, 14, 12)
        il.setSpacing(4)
        a = QLabel("DATASET")
        a.setStyleSheet(f"color: {MUTED2}; font-size: 9px; font-weight: 800; letter-spacing: 1.2px;")
        b = QLabel("hotel_bookings.csv")
        b.setStyleSheet(f"color: {TEXT}; font-size: 12px; font-weight: 700;")
        c = QLabel("119,390 raw rows • 87,228 cleaned")
        c.setStyleSheet(f"color: {MUTED}; font-size: 10px;")
        il.addWidget(a); il.addWidget(b); il.addWidget(c)
        lay.addWidget(info)

    # ---------------- Main ----------------
    def _build_main(self, root_layout):
        self.main = QFrame()
        self.main.setStyleSheet("background: transparent; border: none;")
        root_layout.addWidget(self.main, 1)
        main_lay = QVBoxLayout(self.main)
        main_lay.setContentsMargins(28, 22, 28, 18)
        main_lay.setSpacing(16)

        # Header
        header = QFrame()
        header.setStyleSheet("background: transparent; border: none;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(0, 0, 0, 0)
        hl.setSpacing(12)

        left = QVBoxLayout()
        left.setSpacing(4)
        self.eyebrow = QLabel("EXECUTIVE DASHBOARD")
        self.eyebrow.setStyleSheet(f"color: {ACCENT}; font-size: 10px; font-weight: 800; letter-spacing: 2px;")
        self.page_title = QLabel("Executive Overview")
        self.page_title.setStyleSheet(f"color: {TEXT}; font-size: 34px; font-weight: 900;")
        self.page_sub = QLabel("Performance, cancellations, revenue and demand insights from hotel booking data")
        self.page_sub.setStyleSheet(f"color: {MUTED}; font-size: 12px;")
        left.addWidget(self.eyebrow)
        left.addWidget(self.page_title)
        left.addWidget(self.page_sub)
        hl.addLayout(left, 1)

        # Header actions
        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.btn_prev_q = self._make_button("← Prev", kind="soft")
        self.btn_prev_q.clicked.connect(self.prev_question)
        self.btn_next_q = self._make_button("Next →", kind="soft")
        self.btn_next_q.clicked.connect(self.next_question)
        self.btn_present = self._make_button("Presentation", kind="soft")
        self.btn_present.clicked.connect(self.toggle_presentation_mode)
        self.btn_reload = self._make_button("Refresh KPIs", kind="soft")
        self.btn_reload.clicked.connect(self._load_kpis_async)
        self.btn_run_all = self._make_button("Run All Analyses", kind="accent")
        self.btn_run_all.clicked.connect(self.run_all)
        self.btn_full = self._make_button("Fullscreen", kind="soft")
        self.btn_full.clicked.connect(self.toggle_fullscreen)
        actions.addWidget(self.btn_prev_q)
        actions.addWidget(self.btn_next_q)
        actions.addWidget(self.btn_present)
        actions.addWidget(self.btn_reload)
        actions.addWidget(self.btn_full)
        actions.addWidget(self.btn_run_all)
        hl.addLayout(actions)
        main_lay.addWidget(header)

        self.presentation_mode = False

        # Progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setFixedHeight(14)
        self.progress.setTextVisible(True)
        self.progress.setFormat("%p%  •  %v/%m")
        self.progress.setStyleSheet(self.progress.styleSheet() + f"QProgressBar {{ color: {MUTED}; font-size: 9px; font-weight: 700; }}")
        main_lay.addWidget(self.progress)

        # Stacked content area
        self.content_stack = QFrame()
        self.content_stack.setStyleSheet("background: transparent; border: none;")
        self.content_stack_layout = QVBoxLayout(self.content_stack)
        self.content_stack_layout.setContentsMargins(0, 0, 0, 0)
        self.content_stack_layout.setSpacing(0)
        main_lay.addWidget(self.content_stack, 1)

        # Status bar
        status = QFrame()
        status.setStyleSheet(f"background: rgba(255,255,255,0.03); border: 1px solid {BORDER}; border-radius: 10px;")
        sl = QHBoxLayout(status)
        sl.setContentsMargins(14, 8, 14, 8)
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet(f"color: {GREEN}; font-size: 10px;")
        self.status_text = QLabel("Ready")
        self.status_text.setStyleSheet(f"color: {MUTED}; font-size: 11px;")
        sl.addWidget(self.status_dot)
        sl.addWidget(self.status_text, 1)
        self.status_right = QLabel(f"{len(self.questions)} questions loaded")
        self.status_right.setStyleSheet(f"color: {MUTED2}; font-size: 11px;")
        sl.addWidget(self.status_right)
        main_lay.addWidget(status)

    def _make_button(self, text, kind="soft"):
        btn = QPushButton(text)
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        btn.setMinimumHeight(42)
        if kind == "accent":
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT2});
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 10px 20px;
                    font-size: 12px;
                    font-weight: 800;
                }}
                QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #7D8DFF, stop:1 #9A6FFF); }}
                QPushButton:pressed {{ background: #5667E8; }}
                QPushButton:disabled {{ background: #2A3450; color: #7A869E; }}
            """)
        elif kind == "danger_soft":
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: rgba(248,113,113,0.10); color: #FCA5A5;
                    border: 1px solid rgba(248,113,113,0.25); border-radius: 12px;
                    padding: 10px 18px; font-size: 12px; font-weight: 700;
                }}
                QPushButton:hover {{ background: rgba(248,113,113,0.18); }}
            """)
        else:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: rgba(255,255,255,0.04);
                    color: {TEXT};
                    border: 1px solid {BORDER};
                    border-radius: 12px;
                    padding: 10px 18px;
                    font-size: 12px;
                    font-weight: 700;
                }}
                QPushButton:hover {{
                    background: rgba(255,255,255,0.08);
                    border: 1px solid {BORDER2};
                }}
                QPushButton:pressed {{ background: rgba(255,255,255,0.12); }}
                QPushButton:disabled {{ color: #7A869E; background: rgba(255,255,255,0.02); }}
            """)
        return btn

    # ---------------- Navigation / Filters ----------------
    def _filter_questions(self):
        text = (self.search_box.text() or '').strip().lower() if hasattr(self, 'search_box') else ''
        cat = self.filter_box.currentText() if hasattr(self, 'filter_box') else 'All Categories'
        for q in self.questions:
            card = self.question_cards.get(q['id'])
            if not card:
                continue
            hay = f"q{q['num']:02d} {q.get('display_title','')} {q.get('category','')}".lower()
            ok_text = (not text) or (text in hay)
            ok_cat = (cat == 'All Categories') or (q.get('category') == cat)
            card.setVisible(ok_text and ok_cat)

    def _question_index(self, qid=None):
        if qid is None:
            qid = self.current_q['id'] if self.current_q else None
        for i, q in enumerate(self.questions):
            if q['id'] == qid:
                return i
        return -1

    def next_question(self):
        if not self.questions:
            return
        idx = self._question_index()
        if idx < 0:
            self._show_question(self.questions[0])
        else:
            self._show_question(self.questions[(idx + 1) % len(self.questions)])

    def prev_question(self):
        if not self.questions:
            return
        idx = self._question_index()
        if idx < 0:
            self._show_question(self.questions[-1])
        else:
            self._show_question(self.questions[(idx - 1) % len(self.questions)])

    def toggle_presentation_mode(self):
        self.presentation_mode = not getattr(self, 'presentation_mode', False)
        # Hide side panel details in presentation mode by collapsing right side widgets
        for name in ('search_box','filter_box'):
            pass
        # Re-render current view to apply mode
        if self.current_q:
            self._show_question(self.current_q)
        else:
            self._show_overview()
        self.btn_present.setText('Exit Presentation' if self.presentation_mode else 'Presentation')
        self.status_text.setText('Presentation mode ON (charts focus)' if self.presentation_mode else 'Presentation mode OFF')

    def copy_insight(self):
        if not self.current_q:
            return
        ins = INSIGHTS.get(self.current_q['num'], {})
        headline = ins.get('headline', '')
        bullets = ins.get('bullets', [])
        text = f"Q{self.current_q['num']:02d} - {self.current_q.get('display_title','')}\n{headline}\n" + "\n".join([f"- {b}" for b in bullets])
        QApplication.clipboard().setText(text)
        self.status_text.setText('Insight copied to clipboard')

    def export_chart(self):
        if not self.current_q:
            return
        charts = find_charts(self.current_q['num'], self.current_q['id'])
        if not charts:
            QMessageBox.information(self, 'No chart', 'No chart image available to export yet.')
            return
        src = charts[min(self.current_chart_index, len(charts)-1)]
        default = str((BASE_DIR / 'exports' / src.name))
        Path(default).parent.mkdir(parents=True, exist_ok=True)
        dest, _ = QFileDialog.getSaveFileName(self, 'Export chart as', default, 'Images (*.png *.jpg)')
        if not dest:
            return
        try:
            import shutil
            shutil.copyfile(src, dest)
            self.status_text.setText(f'Chart exported: {dest}')
        except Exception as e:
            QMessageBox.warning(self, 'Export failed', str(e))

    # ---------------- Content switching ----------------
    def _clear_content(self):
        while self.content_stack_layout.count():
            item = self.content_stack_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

    def _set_nav_active(self, key):
        self.btn_overview.setActive(key == "overview")
        for qid, card in self.question_cards.items():
            card.setActive(qid == key)

    # ---------------- Overview ----------------
    def _show_overview(self):
        self.current_q = None
        self._set_nav_active("overview")
        self.eyebrow.setText("EXECUTIVE DASHBOARD")
        self.page_title.setText("Executive Overview")
        self.page_sub.setText("Performance, cancellations, revenue and demand insights from hotel booking data")
        self._clear_content()

        page = QWidget()
        page.setStyleSheet("background: transparent;")
        pl = QVBoxLayout(page)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(16)

        # KPI row
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(14)
        self.kpi_cards = {}
        defs = [
            ("total", "Total Bookings", "87,228", "Cleaned records used in analysis", CYAN, "▥"),
            ("cancel", "Cancellation Rate", "27.5%", "Canceled bookings share", RED, "◌"),
            ("revenue", "Realized Revenue", "22.97M", "Revenue from non-canceled stays", GREEN, "₪"),
            ("lost", "Lost Revenue", "11.48M", "Potential revenue lost to cancellation", AMBER, "↘"),
            ("adr", "Average ADR", "106.46", "Average daily rate across bookings", ACCENT, "◈"),
        ]
        for key, label, value, hint, color, icon in defs:
            card = KpiCard(label, value, hint, color, icon)
            self.kpi_cards[key] = card
            kpi_row.addWidget(card)
        pl.addLayout(kpi_row)

        # Body
        body = QHBoxLayout()
        body.setSpacing(16)
        pl.addLayout(body, 1)

        # Featured chart panel
        featured = QFrame()
        featured.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        add_shadow(featured, blur=35, y=10, alpha=55)
        fl = QVBoxLayout(featured)
        fl.setContentsMargins(20, 18, 20, 18)
        fl.setSpacing(10)

        fhead = QHBoxLayout()
        ftitle_box = QVBoxLayout()
        fey = QLabel("FEATURED INSIGHT")
        fey.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        self.featured_title = QLabel("Revenue performance by month and year")
        self.featured_title.setStyleSheet(f"color: {TEXT}; font-size: 20px; font-weight: 800;")
        self.featured_sub = QLabel("Q07 — How does total realized revenue change by month and by year?")
        self.featured_sub.setStyleSheet(f"color: {MUTED}; font-size: 11px;")
        ftitle_box.addWidget(fey)
        ftitle_box.addWidget(self.featured_title)
        ftitle_box.addWidget(self.featured_sub)
        fhead.addLayout(ftitle_box, 1)

        self.btn_open_featured = self._make_button("Open Analysis →", kind="soft")
        self.btn_open_featured.clicked.connect(self._open_featured)
        fhead.addWidget(self.btn_open_featured, 0, Qt.AlignTop)
        fl.addLayout(fhead)

        self.featured_chart = ChartView()
        self.featured_chart.setMinimumHeight(420)
        fl.addWidget(self.featured_chart, 1)
        body.addWidget(featured, 7)

        # Right panel
        right = QVBoxLayout()
        right.setSpacing(16)
        body.addLayout(right, 4)

        # Takeaways / Executive Summary
        take = QFrame()
        take.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        add_shadow(take, blur=30, y=8, alpha=45)
        tl = QVBoxLayout(take)
        tl.setContentsMargins(20, 18, 20, 18)
        tl.setSpacing(10)
        te = QLabel("EXECUTIVE SUMMARY")
        te.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        tl.addWidget(te)

        colors = [RED, AMBER, GREEN, ACCENT, CYAN]
        for i, (title, text) in enumerate(EXECUTIVE_SUMMARY[:5]):
            color = colors[i % len(colors)]
            row = QHBoxLayout()
            row.setSpacing(10)
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 10px;")
            dot.setFixedWidth(14)
            row.addWidget(dot, 0, Qt.AlignTop)
            tb = QVBoxLayout()
            tb.setSpacing(2)
            tt = QLabel(title)
            tt.setStyleSheet(f"color: {TEXT}; font-size: 12px; font-weight: 700;")
            tx = QLabel(text)
            tx.setWordWrap(True)
            tx.setStyleSheet(f"color: {MUTED}; font-size: 10px; line-height: 1.4;")
            tb.addWidget(tt)
            tb.addWidget(tx)
            row.addLayout(tb, 1)
            tl.addLayout(row)

        # Team / presentation info
        team_box = QFrame()
        team_box.setStyleSheet(f"background: rgba(255,255,255,0.03); border: 1px solid {BORDER}; border-radius: 12px;")
        tbl = QVBoxLayout(team_box)
        tbl.setContentsMargins(12,10,12,10)
        tbl.setSpacing(3)
        t_lbl = QLabel("PRESENTATION")
        t_lbl.setStyleSheet(f"color: {MUTED2}; font-size: 8px; font-weight: 800; letter-spacing: 1.3px;")
        tbl.addWidget(t_lbl)
        tbl.addWidget(self._small_info(f"Team: {BRANDING.get('team','')}"))
        tbl.addWidget(self._small_info(f"Members: {BRANDING.get('members','')}"))
        tbl.addWidget(self._small_info(f"Presented to: {BRANDING.get('presented_to','')}"))
        tbl.addWidget(self._small_info(f"Course: {BRANDING.get('course','')}"))
        tl.addWidget(team_box)
        right.addWidget(take)

        # Quick charts
        quick = QFrame()
        quick.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        add_shadow(quick, blur=30, y=8, alpha=45)
        ql = QVBoxLayout(quick)
        ql.setContentsMargins(20, 18, 20, 18)
        ql.setSpacing(10)
        qhead = QHBoxLayout()
        qe = QLabel("QUICK ACCESS")
        qe.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        qhead.addWidget(qe)
        qhead.addStretch()
        qhint = QLabel("Open an analysis")
        qhint.setStyleSheet(f"color: {MUTED2}; font-size: 10px;")
        qhead.addWidget(qhint)
        ql.addLayout(qhead)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(10)
        self.quick_cards = []
        picks = self._pick_questions([1, 4, 11, 14])
        for i, q in enumerate(picks):
            r, c = divmod(i, 2)
            card = self._make_quick_card(q)
            grid.addWidget(card, r, c)
            self.quick_cards.append(card)
        ql.addLayout(grid)
        right.addWidget(quick, 1)

        self.content_stack_layout.addWidget(page)
        self._refresh_featured()
        self._update_quick_cards()
        self.status_text.setText("Executive overview ready")

    def _small_info(self, text):
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setStyleSheet(f"color: {MUTED}; font-size: 9px;")
        return lbl

    def _pick_questions(self, nums):
        picks = []
        for n in nums:
            q = next((x for x in self.questions if x["num"] == n), None)
            if q:
                picks.append(q)
        for q in self.questions:
            if q not in picks and len(picks) < 4:
                picks.append(q)
        return picks[:4]

    def _make_quick_card(self, q):
        card = QFrame()
        card.setCursor(QCursor(Qt.PointingHandCursor))
        card.setStyleSheet(f"""
            QFrame {{
                background: {SURFACE2};
                border: 1px solid {BORDER};
                border-radius: 14px;
            }}
            QFrame:hover {{
                border: 1px solid {BORDER2};
                background: {SURFACE3};
            }}
        """)
        vl = QVBoxLayout(card)
        vl.setContentsMargins(10, 10, 10, 10)
        vl.setSpacing(8)
        thumb = ChartView()
        thumb.setMinimumHeight(120)
        thumb.setMaximumHeight(160)
        thumb.setStyleSheet("background: #F8FAFC; border: 1px solid #D9E2F0; border-radius: 10px;")
        vl.addWidget(thumb)
        name = QLabel(f"Q{q['num']:02d}  {q['display_title']}")
        name.setWordWrap(True)
        name.setStyleSheet(f"color: {TEXT}; font-size: 10px; font-weight: 700;")
        vl.addWidget(name)
        card._thumb = thumb
        card._q = q
        card.mousePressEvent = lambda e, qq=q: self._show_question(qq)
        return card

    def _update_quick_cards(self):
        for card in getattr(self, "quick_cards", []):
            q = card._q
            charts = find_charts(q["num"], q["id"])
            card._thumb.setPixmapPath(charts[0] if charts else None, "No chart", "Run analysis")

    def _open_featured(self):
        q = next((x for x in self.questions if x["num"] == 7), None)
        if q:
            self._show_question(q)

    def _refresh_featured(self):
        # Featured chart exists only on the overview page.
        if self.current_q is not None:
            return
        if not hasattr(self, "featured_chart"):
            return
        try:
            q = next((x for x in self.questions if x["num"] == 7), None)
            chart = None
            if q:
                charts = find_charts(q["num"], q["id"])
                chart = charts[0] if charts else None
            self.featured_chart.setPixmapPath(chart, "Revenue chart not generated yet", "Run Q07 (or Run All Analyses) to generate this chart.")
        except RuntimeError:
            # Widget was deleted after a page switch; ignore safely.
            return

    # ---------------- Question page ----------------
    def _show_question(self, q):
        self.current_q = q
        self.current_chart_index = 0
        self._set_nav_active(q["id"])
        self.eyebrow.setText(f"BUSINESS QUESTION {q['num']:02d} / {len(self.questions):02d}")
        self.page_title.setText(q["display_title"])
        cat = q.get("category", "Insights")
        self.page_sub.setText(f"{cat}  •  questions/{q['path'].name}")
        self._clear_content()

        page = QWidget()
        page.setStyleSheet("background: transparent;")
        pl = QHBoxLayout(page)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(16)

        # Left: chart
        chart_card = QFrame()
        chart_card.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        add_shadow(chart_card, blur=35, y=10, alpha=55)
        cl = QVBoxLayout(chart_card)
        cl.setContentsMargins(20, 18, 20, 18)
        cl.setSpacing(12)

        head = QHBoxLayout()
        hleft = QVBoxLayout()
        he = QLabel("VISUAL ANALYSIS")
        he.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        self.chart_name = QLabel("")
        self.chart_name.setStyleSheet(f"color: {MUTED}; font-size: 11px;")
        hleft.addWidget(he)
        hleft.addWidget(self.chart_name)
        head.addLayout(hleft, 1)

        nav = QHBoxLayout()
        nav.setSpacing(8)
        self.btn_prev = self._make_button("◀", kind="soft")
        self.btn_prev.setFixedWidth(48)
        self.btn_prev.clicked.connect(self.prev_chart)
        self.btn_next = self._make_button("▶", kind="soft")
        self.btn_next.setFixedWidth(48)
        self.btn_next.clicked.connect(self.next_chart)
        self.chart_counter = QLabel("0 / 0")
        self.chart_counter.setAlignment(Qt.AlignCenter)
        self.chart_counter.setMinimumWidth(140)
        self.chart_counter.setStyleSheet(f"color: {TEXT}; background: rgba(255,255,255,0.04); border: 1px solid {BORDER}; border-radius: 10px; padding: 8px 12px; font-size: 11px; font-weight: 700;")
        nav.addWidget(self.btn_prev)
        nav.addWidget(self.chart_counter)
        nav.addWidget(self.btn_next)
        head.addLayout(nav)
        cl.addLayout(head)

        self.chart_view = ChartView()
        cl.addWidget(self.chart_view, 1)
        pl.addWidget(chart_card, 7)

        # Right panel
        right = QVBoxLayout()
        right.setSpacing(16)
        pl.addLayout(right, 4)

        # Details card
        details = QFrame()
        details.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        dl = QVBoxLayout(details)
        dl.setContentsMargins(20, 18, 20, 18)
        dl.setSpacing(10)
        de = QLabel("QUESTION DETAILS")
        de.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        dl.addWidget(de)

        meta = CATEGORY.get(cat, CATEGORY["Insights"])
        pill = QLabel(f"  {cat}  ")
        pill.setFixedHeight(28)
        pill.setStyleSheet(f"background: {meta['soft']}; color: {meta['color']}; border-radius: 9px; font-size: 10px; font-weight: 800;")
        rowp = QHBoxLayout(); rowp.addWidget(pill); rowp.addStretch()
        dl.addLayout(rowp)

        desc = (q.get("desc") or "").strip()
        desc_lines = [l for l in desc.splitlines() if l.strip() and not l.lower().startswith("chart:")]
        source = [l for l in desc_lines if l.lower().startswith("source:")]
        main_desc = [l for l in desc_lines if not l.lower().startswith("source:")]
        desc_text = "\n".join(main_desc[:5]).strip() or "Run the analysis to compute the answer and generate the chart."
        desc_lbl = QLabel(desc_text)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet(f"color: {MUTED}; font-size: 11px; line-height: 1.5;")
        dl.addWidget(desc_lbl)
        if source:
            s = QLabel(source[0])
            s.setWordWrap(True)
            s.setStyleSheet(f"color: {MUTED2}; font-size: 10px;")
            dl.addWidget(s)

        info = QFrame()
        info.setStyleSheet(f"background: rgba(255,255,255,0.03); border: 1px solid {BORDER}; border-radius: 12px;")
        il = QVBoxLayout(info)
        il.setContentsMargins(12, 10, 12, 10)
        il.setSpacing(6)
        def meta_row(k, v):
            r = QHBoxLayout()
            a = QLabel(k)
            a.setStyleSheet(f"color: {MUTED2}; font-size: 10px;")
            a.setFixedWidth(90)
            b = QLabel(v)
            b.setWordWrap(True)
            b.setStyleSheet(f"color: {TEXT}; font-size: 10px; font-weight: 600;")
            r.addWidget(a)
            r.addWidget(b, 1)
            il.addLayout(r)
        meta_row("Script", f"questions/{q['path'].name}")
        self.meta_charts = QLabel("")
        self.meta_charts.setStyleSheet(f"color: {TEXT}; font-size: 10px; font-weight: 600;")
        # add charts row
        r = QHBoxLayout(); a = QLabel("Charts"); a.setFixedWidth(90); a.setStyleSheet(f"color: {MUTED2}; font-size: 10px;"); r.addWidget(a); r.addWidget(self.meta_charts,1); il.addLayout(r)
        meta_row("Dataset", "hotel_bookings.csv (cleaned)")
        dl.addWidget(info)
        right.addWidget(details)

        # Insight card
        ins = QFrame()
        ins.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        ily = QVBoxLayout(ins)
        ily.setContentsMargins(20, 18, 20, 18)
        ily.setSpacing(10)
        ie = QLabel("KEY INSIGHT")
        ie.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        ily.addWidget(ie)
        insight = INSIGHTS.get(q['num'], {})
        headline = insight.get('headline') or 'Run the analysis to see the result summary.'
        self.insight_headline = QLabel(headline)
        self.insight_headline.setWordWrap(True)
        self.insight_headline.setStyleSheet(f"color: {TEXT}; font-size: 13px; font-weight: 800; line-height: 1.4;")
        ily.addWidget(self.insight_headline)
        bullets = insight.get('bullets') or ["Insight summary will appear here once results are available."]
        for b in bullets[:4]:
            row = QHBoxLayout(); row.setSpacing(8)
            dot = QLabel("◆")
            dot.setStyleSheet(f"color: {meta['color']}; font-size: 9px;")
            dot.setFixedWidth(14)
            lbl = QLabel(b)
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f"color: {MUTED}; font-size: 10px; line-height: 1.4;")
            row.addWidget(dot, 0, Qt.AlignTop)
            row.addWidget(lbl, 1)
            ily.addLayout(row)
        right.addWidget(ins)

        # Actions
        actions = QFrame()
        actions.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        al = QVBoxLayout(actions)
        al.setContentsMargins(20, 18, 20, 18)
        al.setSpacing(10)
        ae = QLabel("ACTIONS")
        ae.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        al.addWidget(ae)
        self.btn_run = self._make_button("▶  Run This Analysis", kind="accent")
        self.btn_run.clicked.connect(self.run_current)
        al.addWidget(self.btn_run)
        ar = QHBoxLayout(); ar.setSpacing(8)
        b1 = self._make_button("Open Script", kind="soft"); b1.clicked.connect(self.open_script)
        b2 = self._make_button("Open Chart", kind="soft"); b2.clicked.connect(self.open_chart)
        b3 = self._make_button("Charts Folder", kind="soft"); b3.clicked.connect(self.open_charts_folder)
        ar.addWidget(b1); ar.addWidget(b2); ar.addWidget(b3)
        al.addLayout(ar)
        ar2 = QHBoxLayout(); ar2.setSpacing(8)
        b4 = self._make_button("Copy Insight", kind="soft"); b4.clicked.connect(self.copy_insight)
        b5 = self._make_button("Export Chart As...", kind="soft"); b5.clicked.connect(self.export_chart)
        ar2.addWidget(b4); ar2.addWidget(b5)
        al.addLayout(ar2)
        right.addWidget(actions)

        # Output
        out = QFrame()
        out.setStyleSheet(f"background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 20px;")
        ol = QVBoxLayout(out)
        ol.setContentsMargins(20, 18, 20, 18)
        ol.setSpacing(10)
        oh = QHBoxLayout()
        oe = QLabel("OUTPUT LOG")
        oe.setStyleSheet(f"color: {ACCENT}; font-size: 9px; font-weight: 800; letter-spacing: 1.8px;")
        oh.addWidget(oe); oh.addStretch()
        clear = self._make_button("Clear", kind="soft")
        clear.setFixedWidth(80); clear.setMinimumHeight(34)
        clear.clicked.connect(lambda: self.output.clear())
        oh.addWidget(clear)
        ol.addLayout(oh)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setPlaceholderText("Run the analysis to see output here...")
        ol.addWidget(self.output, 1)
        right.addWidget(out, 1)

        self.content_stack_layout.addWidget(page)
        self._refresh_chart()
        self.status_text.setText(f"Viewing Q{q['num']:02d} — {q['display_title']}")

    # ---------------- Chart display ----------------
    def _refresh_chart(self):
        if not self.current_q:
            return
        charts = find_charts(self.current_q["num"], self.current_q["id"])
        self.current_q["charts"] = charts
        if self.current_chart_index >= len(charts):
            self.current_chart_index = max(0, len(charts) - 1)
        if charts:
            path = charts[self.current_chart_index]
            self.chart_view.setPixmapPath(path)
            self.chart_name.setText(path.name)
            self.chart_counter.setText(f"{self.current_chart_index + 1} / {len(charts)}")
        else:
            self.chart_view.setPixmapPath(None, "No chart generated yet", "Click “Run This Analysis” to generate the chart.")
            self.chart_name.setText("Chart will appear here after running the analysis")
            self.chart_counter.setText("0 / 0")
        if hasattr(self, "meta_charts"):
            self.meta_charts.setText(str(len(charts)))
        # update sidebar dot
        card = self.question_cards.get(self.current_q["id"])
        if card:
            card.refresh_dot()

    def prev_chart(self):
        if not self.current_q:
            return
        charts = find_charts(self.current_q["num"], self.current_q["id"])
        if not charts:
            return
        self.current_chart_index = (self.current_chart_index - 1) % len(charts)
        self._refresh_chart()

    def next_chart(self):
        if not self.current_q:
            return
        charts = find_charts(self.current_q["num"], self.current_q["id"])
        if not charts:
            return
        self.current_chart_index = (self.current_chart_index + 1) % len(charts)
        self._refresh_chart()

    # ---------------- Run logic ----------------
    def set_busy(self, busy: bool, message: str = "", determinate: bool = False, total: int = 0, value: int = 0):
        self.btn_run_all.setEnabled(not busy)
        self.btn_reload.setEnabled(not busy)
        if hasattr(self, "btn_run"):
            try:
                self.btn_run.setEnabled(not busy)
            except RuntimeError:
                pass
        self.progress.setVisible(busy)
        if busy and determinate:
            self.progress.setRange(0, max(1, total))
            self.progress.setValue(max(0, min(value, total)))
        elif busy:
            self.progress.setRange(0, 0)
        else:
            self.progress.setRange(0, 1)
            self.progress.setValue(0)
        if busy:
            self.status_dot.setStyleSheet(f"color: {AMBER}; font-size: 10px;")
            self.status_text.setText(message or "Working...")
        else:
            self.status_dot.setStyleSheet(f"color: {GREEN}; font-size: 10px;")

    def run_current(self):
        if not self.current_q:
            return
        self._run_questions([self.current_q])

    def run_all(self):
        if not self.questions:
            return
        r = QMessageBox.question(self, "Run all analyses", f"Run all {len(self.questions)} question scripts?\n\nThis will regenerate chart outputs.",
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if r != QMessageBox.Yes:
            return
        # if on overview, switch to first question so output is visible
        if self.current_q is None and self.questions:
            self._show_question(self.questions[0])
        self._run_questions(list(self.questions))

    def _run_questions(self, qs: list[dict]):
        if self.worker and self.worker.isRunning():
            return
        self._queue = list(qs)
        self._queue_total = len(qs)
        self._queue_done = 0
        if hasattr(self, "output") and len(qs) > 1:
            self.output.clear()
            self.output.append(f"Running {len(qs)} analyses...\n")
        self._run_next()

    def _run_next(self):
        if not self._queue:
            self.set_busy(False)
            self.status_text.setText(f"All analyses finished ({self._queue_total}/{self._queue_total})")
            self.progress.setVisible(False)
            if self.current_q is None:
                self._refresh_featured()
                self._update_quick_cards_safe()
            self._load_kpis_async()
            for q in self.questions:
                card = self.question_cards.get(q["id"])
                if card:
                    try:
                        card.refresh_dot()
                    except RuntimeError:
                        pass
            return
        # update progress in determinate mode
        if hasattr(self, 'progress'):
            self.progress.setRange(0, max(1, self._queue_total))
            self.progress.setValue(min(self._queue_done, self._queue_total))
        q = self._queue.pop(0)
        self.set_busy(True, f"Running Q{q['num']:02d} — {q['display_title']} ({self._queue_done + 1}/{self._queue_total})",
                      determinate=True, total=self._queue_total, value=self._queue_done)
        if hasattr(self, "output"):
            try:
                self.output.append(f"\n{'='*70}\n▶ Q{q['num']:02d}: {q['display_title']}\n   {q['path'].name}\n{'='*70}")
            except RuntimeError:
                pass
        self.worker = RunWorker(q)
        self.worker.finished_sig.connect(self._on_run_finished)
        self.worker.start()

    def _on_run_finished(self, q: dict, code: int, out: str):
        self._queue_done += 1
        if hasattr(self, "output"):
            try:
                text = (out or "").strip() or "(no output)"
                # trim very long output for UI
                if len(text) > 12000:
                    text = text[:12000] + "\n...[truncated]..."
                self.output.append(text)
                self.output.append(f"\n[{'SUCCESS' if code == 0 else f'EXIT {code}'}]\n")
                sb = self.output.verticalScrollBar()
                sb.setValue(sb.maximum())
            except RuntimeError:
                # Output widget was destroyed (page switched); ignore.
                pass

        q["charts"] = find_charts(q["num"], q["id"])
        card = self.question_cards.get(q["id"])
        if card:
            card.refresh_dot()

        if self.current_q and self.current_q["id"] == q["id"]:
            try:
                self._refresh_chart()
            except RuntimeError:
                pass

        if self._queue:
            QTimer.singleShot(120, self._run_next)
        else:
            self._run_next()  # will finalize

    def _update_quick_cards_safe(self):
        try:
            self._update_quick_cards()
        except Exception:
            pass

    # ---------------- KPI loading ----------------
    def _load_kpis_async(self):
        self.status_text.setText("Loading KPIs from dataset...")
        self.kpi_thread = KpiWorker()
        self.kpi_thread.loaded.connect(self._apply_kpis)
        self.kpi_thread.start()

    def _apply_kpis(self, kpis: dict):
        mapping = {"total": "total", "cancel": "cancel", "revenue": "revenue", "lost": "lost", "adr": "adr"}
        for src, key in mapping.items():
            card = self.kpi_cards.get(key)
            if card and src in kpis:
                try:
                    card.setValue(str(kpis[src]))
                except RuntimeError:
                    pass
        if not (self.worker and self.worker.isRunning()):
            try:
                self.status_text.setText("Ready")
            except RuntimeError:
                pass

    # ---------------- Actions ----------------
    def open_script(self):
        if self.current_q:
            self._open_path(self.current_q["path"])

    def open_chart(self):
        if not self.current_q:
            return
        charts = find_charts(self.current_q["num"], self.current_q["id"])
        if not charts:
            QMessageBox.information(self, "No chart", "No chart image is available yet. Run the analysis first.")
            return
        idx = min(self.current_chart_index, len(charts)-1)
        self._open_path(charts[idx])

    def open_charts_folder(self):
        self._open_path(CHARTS_DIR)

    def _open_path(self, path: Path):
        try:
            p = str(path)
            if sys.platform.startswith("linux"):
                subprocess.Popen(["xdg-open", p])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", p])
            elif os.name == "nt":
                os.startfile(p)  # type: ignore
        except Exception as e:
            QMessageBox.warning(self, "Open failed", f"Could not open:\n{path}\n\n{e}")

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.btn_full.setText("Fullscreen")
        else:
            self.showFullScreen()
            self.btn_full.setText("Exit Fullscreen")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F11:
            self.toggle_fullscreen()
        elif event.key() == Qt.Key_Escape and self.isFullScreen():
            self.toggle_fullscreen()
        elif event.key() == Qt.Key_R and event.modifiers() & Qt.ControlModifier:
            self.run_current()
        elif event.key() in (Qt.Key_Right, Qt.Key_PageDown):
            self.next_question()
        elif event.key() in (Qt.Key_Left, Qt.Key_PageUp):
            self.prev_question()
        elif event.key() == Qt.Key_Home:
            self._show_overview()
        elif event.key() == Qt.Key_P and (event.modifiers() & Qt.ControlModifier):
            self.toggle_presentation_mode()
        else:
            super().keyPressEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Dark palette baseline
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(BG))
    pal.setColor(QPalette.WindowText, QColor(TEXT))
    pal.setColor(QPalette.Base, QColor(SURFACE))
    pal.setColor(QPalette.AlternateBase, QColor(SURFACE2))
    pal.setColor(QPalette.Text, QColor(TEXT))
    pal.setColor(QPalette.Button, QColor(SURFACE2))
    pal.setColor(QPalette.ButtonText, QColor(TEXT))
    pal.setColor(QPalette.Highlight, QColor(ACCENT))
    pal.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    app.setPalette(pal)

    font = QFont("Segoe UI")
    font.setPointSize(10)
    app.setFont(font)

    w = DashboardWindow()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
