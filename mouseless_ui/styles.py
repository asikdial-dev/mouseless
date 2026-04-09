# mouseless_ui/styles.py
# Central QSS stylesheet – edit colours here only.

BRAND_PURPLE   = "#6C1D95"
BRAND_PURPLE_D = "#5A147C"   # darker (hover)
BG_APP         = "#F3F0FF"   # window background
BG_CARD        = "#FFFFFF"
BORDER_LIGHT   = "#E0D7FF"
TEXT_MAIN      = "#1A1A2E"
TEXT_MUTED     = "#666680"
TEXT_DANGER    = "#B00020"
SUCCESS_GREEN  = "#1B7F4A"


STYLESHEET = f"""
/* ── Global ─────────────────────────────────────── */
QWidget {{
    background-color: {BG_APP};
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 10pt;
    color: {TEXT_MAIN};
}}

/* ── Card frame ──────────────────────────────────── */
QFrame#Card {{
    background-color: {BG_CARD};
    border-radius: 16px;
    border: 1.5px solid {BORDER_LIGHT};
}}

/* ── Typography ──────────────────────────────────── */
QLabel#TitleLabel {{
    font-size: 28px;
    font-weight: 800;
    color: {BRAND_PURPLE};
    letter-spacing: 1px;
}}
QLabel#SubtitleLabel {{
    font-size: 11pt;
    color: {TEXT_MUTED};
    line-height: 1.5;
}}
QLabel#LicenseLabel {{
    font-size: 9pt;
    color: {TEXT_MUTED};
}}
QLabel#SectionTitle {{
    font-size: 10pt;
    font-weight: 700;
    color: {TEXT_MAIN};
    margin-top: 6px;
}}
QLabel#HelpLabel {{
    font-size: 9pt;
    color: {TEXT_MUTED};
}}
QLabel#ValueLabel {{
    font-size: 10pt;
    font-weight: 600;
    color: {BRAND_PURPLE};
    min-width: 52px;
}}
QLabel#StatusLabel {{
    font-size: 9.5pt;
    color: {TEXT_MUTED};
    padding: 4px 0;
}}
QLabel#FooterLabel {{
    font-size: 8.5pt;
    color: #AAAAAA;
    letter-spacing: 0.5px;
}}

/* ── Separator ───────────────────────────────────── */
QFrame[frameShape="4"] {{
    color: {BORDER_LIGHT};
    max-height: 1px;
}}

/* ── ComboBox ────────────────────────────────────── */
QComboBox {{
    border: 1.5px solid {BORDER_LIGHT};
    border-radius: 8px;
    padding: 5px 10px;
    background: {BG_CARD};
    min-height: 28px;
}}
QComboBox:focus {{
    border-color: {BRAND_PURPLE};
}}
QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}

/* ── Slider ──────────────────────────────────────── */
QSlider::groove:horizontal {{
    height: 6px;
    background: {BORDER_LIGHT};
    border-radius: 3px;
}}
QSlider::sub-page:horizontal {{
    background: {BRAND_PURPLE};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {BRAND_PURPLE};
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
    border: 2px solid {BG_CARD};
}}
QSlider::handle:horizontal:hover {{
    background: {BRAND_PURPLE_D};
}}

/* ── Buttons ─────────────────────────────────────── */
QPushButton {{
    border: 1.5px solid {BORDER_LIGHT};
    border-radius: 10px;
    padding: 7px 16px;
    background: {BG_CARD};
    font-weight: 600;
}}
QPushButton:hover {{
    background: #EDE5FF;
    border-color: {BRAND_PURPLE};
}}
QPushButton#PrimaryButton {{
    background: {BRAND_PURPLE};
    color: #FFFFFF;
    border: none;
    padding: 8px 20px;
}}
QPushButton#PrimaryButton:hover {{
    background: {BRAND_PURPLE_D};
}}
QPushButton#PrimaryButton:disabled {{
    background: #C0A8D8;
    color: #EEEEEE;
}}
QPushButton#SecondaryButton:disabled {{
    color: #BBBBBB;
    border-color: #E0E0E0;
    background: #F8F8F8;
}}
QPushButton#DangerButton {{
    color: {TEXT_DANGER};
    border-color: #FFCDD2;
}}
QPushButton#DangerButton:hover {{
    background: #FFEBEE;
}}

/* ── Click Test Area ─────────────────────────────── */
QPushButton#TestButton {{
    background: {BG_CARD};
    border: 2px dashed {BRAND_PURPLE};
    border-radius: 12px;
    font-size: 10.5pt;
    font-weight: 600;
    color: {BRAND_PURPLE};
    min-height: 64px;
}}
QPushButton#TestButton:hover {{
    background: #F0E8FF;
}}
QPushButton#TestButton:pressed {{
    background: #E0D0FF;
}}

/* ── Status pill ─────────────────────────────────── */
QLabel#StatusPill {{
    border-radius: 10px;
    padding: 4px 12px;
    font-size: 9.5pt;
    font-weight: 600;
}}
"""

# Dynamic status pill colours (applied via setStyleSheet)
STATUS_IDLE    = f"background:#F0F0F0; color:{TEXT_MUTED};"
STATUS_RUNNING = f"background:#D4EDDA; color:{SUCCESS_GREEN};"
STATUS_STOPPED = f"background:#FFE5E5; color:{TEXT_DANGER};"
STATUS_ERROR   = f"background:#FFE5E5; color:{TEXT_DANGER};"