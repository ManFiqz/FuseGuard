"""
Generates FuseGuard_Presentation.pptx in the same folder as this script.
Run: python docs/generate_pptx.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend', 'venv', 'Lib', 'site-packages'))

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

# ── Colour palette ────────────────────────────────────────────────────────────
BG_DARK    = RGBColor(0x0F, 0x11, 0x17)   # near-black background
BG_CARD    = RGBColor(0x1A, 0x1D, 0x27)   # card background
ACCENT     = RGBColor(0x4F, 0x8E, 0xF7)   # blue accent
ACCENT2    = RGBColor(0x7C, 0x3A, 0xED)   # purple accent
GREEN      = RGBColor(0x22, 0xC5, 0x5E)
YELLOW     = RGBColor(0xF5, 0x9E, 0x0B)
RED        = RGBColor(0xEF, 0x44, 0x44)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT      = RGBColor(0xE2, 0xE8, 0xF0)
MUTED      = RGBColor(0x88, 0x92, 0xA4)
BORDER     = RGBColor(0x2D, 0x31, 0x48)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

blank_layout = prs.slide_layouts[6]  # completely blank


# ── Helpers ───────────────────────────────────────────────────────────────────

def add_slide():
    slide = prs.slides.add_slide(blank_layout)
    # Dark background rectangle
    bg = slide.shapes.add_shape(1, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    bg.line.fill.background()
    return slide


def txt(slide, text, x, y, w, h,
        size=18, bold=False, color=LIGHT, align=PP_ALIGN.LEFT,
        italic=False, wrap=True):
    txb = slide.shapes.add_textbox(x, y, w, h)
    txb.word_wrap = wrap
    tf  = txb.text_frame
    tf.word_wrap = wrap
    p   = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txb


def multiline(slide, lines, x, y, w, h, size=16, color=LIGHT, bold=False,
              spacing=1.2, align=PP_ALIGN.LEFT):
    """Add a textbox with multiple paragraphs."""
    txb = slide.shapes.add_textbox(x, y, w, h)
    txb.word_wrap = True
    tf  = txb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.size  = Pt(size)
        run.font.bold  = bold
        run.font.color.rgb = color
        p.space_after  = Pt(size * (spacing - 1))
    return txb


def card(slide, x, y, w, h, fill=BG_CARD, border=BORDER):
    shape = slide.shapes.add_shape(1, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = border
    shape.line.width = Pt(0.75)
    return shape


def accent_bar(slide, x, y, h, color=ACCENT):
    bar = slide.shapes.add_shape(1, x, y, Inches(0.07), h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    return bar


def divider(slide, y, color=BORDER):
    line = slide.shapes.add_shape(1, Inches(0.5), y, Inches(12.33), Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()


def chip(slide, text, x, y, color=ACCENT):
    r, g, b = color[0], color[1], color[2]
    bg_color = RGBColor(r // 5, g // 5, b // 5)
    w = Inches(1.4)
    h = Inches(0.33)
    c = slide.shapes.add_shape(1, x, y, w, h)
    c.fill.solid()
    c.fill.fore_color.rgb = bg_color
    c.line.color.rgb = color
    c.line.width = Pt(0.75)
    txb = slide.shapes.add_textbox(x, y, w, h)
    tf = txb.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = color
    return w + Inches(0.12)


def slide_header(slide, title, subtitle=None):
    accent_bar(slide, Inches(0.38), Inches(0.35), Inches(0.55))
    txt(slide, title, Inches(0.55), Inches(0.32), Inches(12), Inches(0.65),
        size=30, bold=True, color=WHITE)
    if subtitle:
        txt(slide, subtitle, Inches(0.55), Inches(0.9), Inches(10), Inches(0.4),
            size=15, color=MUTED)
    divider(slide, Inches(1.3))


def bullet_card(slide, x, y, w, h, title, bullets, title_color=ACCENT,
                bullet_size=14, title_size=15, icon="▸"):
    card(slide, x, y, w, h)
    accent_bar(slide, x, y + Inches(0.15), h - Inches(0.3))
    txt(slide, title, x + Inches(0.2), y + Inches(0.12), w - Inches(0.3),
        Inches(0.4), size=title_size, bold=True, color=title_color)
    lines = [f"{icon}  {b}" for b in bullets]
    multiline(slide, lines, x + Inches(0.2), y + Inches(0.55),
              w - Inches(0.35), h - Inches(0.7),
              size=bullet_size, color=LIGHT, spacing=1.5)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()

# Gradient-ish accent block on left
left = sl.shapes.add_shape(1, 0, 0, Inches(0.5), SLIDE_H)
left.fill.solid(); left.fill.fore_color.rgb = ACCENT; left.line.fill.background()

# Title
txt(sl, "FuseGuard", Inches(0.8), Inches(1.6), Inches(11), Inches(1.4),
    size=60, bold=True, color=WHITE, align=PP_ALIGN.LEFT)

# Subtitle
txt(sl, "IoT-Based Smart Hotel Room Fuse Box Monitoring System",
    Inches(0.8), Inches(3.05), Inches(10), Inches(0.7),
    size=22, color=LIGHT)

# Tagline
txt(sl, "Real-Time Detection of Circuit Breaker Trips · Automated Alerts · Web Dashboard",
    Inches(0.8), Inches(3.75), Inches(10), Inches(0.5),
    size=14, color=MUTED, italic=True)

divider(sl, Inches(4.5))

# Tech chips
cx = Inches(0.8)
cy = Inches(4.75)
for label, col in [("ESP32", YELLOW), ("Flask", ACCENT), ("React", ACCENT2),
                   ("MQTT", GREEN), ("Socket.IO", RED), ("SQLite", MUTED)]:
    w = chip(sl, label, cx, cy, col)
    cx += w

txt(sl, "Prepared by: Muhamad Aiman Afiq", Inches(0.8), Inches(6.1),
    Inches(6), Inches(0.4), size=13, color=MUTED)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — Problem Statement
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Problem Statement",
             "Why does a hotel need fuse box monitoring?")

problems = [
    ("Manual Inspection",    "Maintenance staff must physically walk to each room to find a tripped breaker.",  RED),
    ("Slow Response",        "Delays in detecting faults lead to guest complaints and negative reviews.",        YELLOW),
    ("Night Shift Gaps",     "Fewer staff on duty at night means faults go unnoticed for hours.",              YELLOW),
    ("No Historical Data",   "Without logs, recurring faults cannot be identified for predictive maintenance.", ACCENT),
    ("High System Costs",    "Commercial smart hotel systems are too expensive for mid-range hotels.",          MUTED),
]

row_h = Inches(0.92)
y0    = Inches(1.45)
for i, (title, desc, col) in enumerate(problems):
    y = y0 + i * (row_h + Inches(0.06))
    card(sl, Inches(0.38), y, Inches(12.57), row_h)
    accent_bar(sl, Inches(0.38), y + Inches(0.12), row_h - Inches(0.24), col)
    txt(sl, title, Inches(0.65), y + Inches(0.12), Inches(2.5), Inches(0.4),
        size=14, bold=True, color=col)
    txt(sl, desc, Inches(0.65), y + Inches(0.48), Inches(11.8), Inches(0.38),
        size=13, color=LIGHT)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — Project Objectives
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Project Objectives")

objs = [
    (ACCENT,  "Objective 1",
     "Develop a Sensor Network",
     "Build an ESP32-based sensor network that monitors the status of circuit breakers "
     "in the hotel room fuse box using reed switches or pushbuttons."),
    (GREEN,   "Objective 2",
     "Assist in Predictive Maintenance",
     "Log every trip event with timestamps to identify recurring faults and assist "
     "maintenance teams in predicting future circuit breaker failures."),
    (ACCENT2, "Objective 3",
     "Build a Web-Based Dashboard",
     "Provide hotel staff with a real-time dashboard that visualises room status, "
     "delivers instant alerts, and supports role-based access control."),
]

col_w = Inches(3.9)
gap   = Inches(0.22)
y0    = Inches(1.5)
h     = Inches(5.5)

for i, (col, label, title, desc) in enumerate(objs):
    x = Inches(0.38) + i * (col_w + gap)
    card(sl, x, y0, col_w, h)

    # Number circle
    num_box = sl.shapes.add_shape(1, x + Inches(0.18), y0 + Inches(0.2),
                                  Inches(0.55), Inches(0.55))
    num_box.fill.solid(); num_box.fill.fore_color.rgb = col
    num_box.line.fill.background()
    txt(sl, str(i + 1), x + Inches(0.18), y0 + Inches(0.2),
        Inches(0.55), Inches(0.55), size=20, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER)

    txt(sl, label, x + Inches(0.85), y0 + Inches(0.25), col_w - Inches(1),
        Inches(0.35), size=10, color=col, bold=True)
    txt(sl, title, x + Inches(0.2), y0 + Inches(0.9), col_w - Inches(0.4),
        Inches(0.55), size=16, bold=True, color=WHITE)
    txt(sl, desc, x + Inches(0.2), y0 + Inches(1.55), col_w - Inches(0.4),
        Inches(3.7), size=13, color=LIGHT, wrap=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — System Architecture
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "System Architecture",
             "Five layers from hardware sensor to browser dashboard")

layers = [
    (YELLOW, "ESP32 Room Node",    "Reads 6 GPIO inputs (reed switches / pushbuttons)\nDebounces signals (50 ms) · publishes MQTT messages\nSends heartbeat every 30 s"),
    (GREEN,  "Mosquitto Broker",   "Lightweight MQTT message broker (port 1883)\nRoutes messages from ESP32 to Flask backend\nRuns locally on the same PC as the backend"),
    (ACCENT, "Flask Backend",      "Python 3 API server (port 5000)\nMQTT listener → Alert Engine → SQLite database\nSocket.IO server pushes events to all browsers"),
    (ACCENT2,"React Frontend",     "Single-page app served from Flask\nLive updates via Socket.IO — no page refresh needed\nRole-based UI for Manager / Technician / Front Desk"),
]

col_w = Inches(2.95)
gap   = Inches(0.16)
y0    = Inches(1.5)
h     = Inches(5.5)
arrow_y = Inches(4.25)

for i, (col, title, desc) in enumerate(layers):
    x = Inches(0.38) + i * (col_w + gap)
    card(sl, x, y0, col_w, h)

    # Coloured top band
    top = sl.shapes.add_shape(1, x, y0, col_w, Inches(0.55))
    top.fill.solid(); top.fill.fore_color.rgb = col
    top.line.fill.background()

    txt(sl, title, x + Inches(0.15), y0 + Inches(0.08), col_w - Inches(0.3),
        Inches(0.42), size=14, bold=True, color=WHITE)
    multiline(sl, desc.split("\n"),
              x + Inches(0.15), y0 + Inches(0.72),
              col_w - Inches(0.3), h - Inches(0.9),
              size=12, color=LIGHT, spacing=1.6)

    # Arrow between cards
    if i < len(layers) - 1:
        ax = x + col_w + Inches(0.01)
        txt(sl, "→", ax, arrow_y, gap + Inches(0.1), Inches(0.4),
            size=20, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

# Wi-Fi label under arrows
txt(sl, "Wi-Fi (LAN)", Inches(3.55), Inches(6.75), Inches(1.8), Inches(0.35),
    size=10, color=MUTED, align=PP_ALIGN.CENTER)
txt(sl, "MQTT", Inches(3.55), Inches(7.05), Inches(1.8), Inches(0.35),
    size=10, color=MUTED, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — How It Works (Step by Step)
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "How It Works",
             "From a tripped breaker to a live dashboard alert in under 5 seconds")

steps = [
    (RED,    "1", "MCB Trips",        "The lever moves, reed switch opens, GPIO reads LOW"),
    (YELLOW, "2", "ESP32 Detects",    "50 ms debounce confirms the change — not a glitch"),
    (YELLOW, "3", "MQTT Published",   'JSON payload sent: {"B2":"TRIPPED"} to broker'),
    (ACCENT, "4", "Backend Receives", "MQTT listener routes message to the Alert Engine"),
    (ACCENT, "5", "Alert Created",    "DB row written, Socket.IO emits new_alert event"),
    (ACCENT2,"6", "Dashboard Updates","All browsers receive the event and update instantly"),
]

row_h = Inches(0.82)
y0    = Inches(1.5)

for i, (col, num, title, desc) in enumerate(steps):
    y = y0 + i * (row_h + Inches(0.07))
    card(sl, Inches(0.38), y, Inches(12.57), row_h)

    # Number circle
    nb = sl.shapes.add_shape(1, Inches(0.55), y + Inches(0.14),
                              Inches(0.53), Inches(0.53))
    nb.fill.solid(); nb.fill.fore_color.rgb = col; nb.line.fill.background()
    txt(sl, num, Inches(0.55), y + Inches(0.14), Inches(0.53), Inches(0.53),
        size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    txt(sl, title, Inches(1.22), y + Inches(0.12), Inches(2.5), Inches(0.38),
        size=14, bold=True, color=col)
    txt(sl, desc,  Inches(1.22), y + Inches(0.46), Inches(11), Inches(0.3),
        size=13, color=LIGHT)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — Hardware: ESP32
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Hardware — ESP32 Room Node",
             "One device per hotel room, installed beside the fuse box")

# Left column — info cards
bullet_card(sl, Inches(0.38), Inches(1.5), Inches(5.8), Inches(2.3),
    "What the ESP32 Does", [
        "Reads 6 GPIO inputs (one per circuit breaker)",
        "Uses INPUT_PULLUP — HIGH = ON, LOW = TRIPPED",
        "Debounces each input with a 50 ms stable window",
        "Publishes JSON to MQTT on every state change",
        "Sends a heartbeat message every 30 seconds",
    ], YELLOW)

bullet_card(sl, Inches(0.38), Inches(3.95), Inches(5.8), Inches(3.0),
    "Libraries Used", [
        "WiFiManager  — captive portal for Wi-Fi setup",
        "PubSubClient — MQTT client",
        "ArduinoJson  — JSON payload builder",
        "Preferences  — saves config to flash (survives reboot)",
    ], ACCENT)

# Right column — pin table
card(sl, Inches(6.45), Inches(1.5), Inches(6.5), Inches(5.45))
txt(sl, "GPIO Pin Mapping", Inches(6.65), Inches(1.6), Inches(6), Inches(0.4),
    size=14, bold=True, color=ACCENT)

headers = ["Circuit", "Label", "Name", "LED GPIO", "Btn GPIO"]
rows    = [
    ["1", "B1", "Lights",   "GPIO 4",  "GPIO 14"],
    ["2", "B2", "AC",       "GPIO 5",  "GPIO 27"],
    ["3", "B3", "Outlets",  "GPIO 18", "GPIO 26"],
    ["4", "B4", "Bathroom", "GPIO 19", "GPIO 25"],
    ["5", "B5", "Kitchen",  "GPIO 21", "GPIO 32"],
    ["6", "B6", "Spare",    "GPIO 22", "GPIO 13"],
]
col_xs  = [Inches(6.65), Inches(7.4), Inches(8.2), Inches(9.35), Inches(10.65)]
col_ws  = [Inches(0.7),  Inches(0.75), Inches(1.1), Inches(1.25), Inches(1.2)]
row_h2  = Inches(0.5)
hy      = Inches(2.1)

for ci, h in enumerate(headers):
    txt(sl, h, col_xs[ci], hy, col_ws[ci], Inches(0.4),
        size=11, bold=True, color=ACCENT)

for ri, row in enumerate(rows):
    ry = hy + Inches(0.42) + ri * row_h2
    if ri % 2 == 0:
        rb = sl.shapes.add_shape(1, Inches(6.48), ry - Inches(0.03),
                                 Inches(6.44), row_h2)
        rb.fill.solid(); rb.fill.fore_color.rgb = RGBColor(0x1E, 0x22, 0x35)
        rb.line.fill.background()
    for ci, cell in enumerate(row):
        col = YELLOW if ci == 1 else (MUTED if ci == 0 else LIGHT)
        txt(sl, cell, col_xs[ci], ry, col_ws[ci], Inches(0.42),
            size=12, color=col)

txt(sl, "⚠  GPIO 34/35/36/39 are INPUT-ONLY — no pull-up support. Avoid for buttons.",
    Inches(6.48), Inches(6.6), Inches(6.4), Inches(0.5),
    size=10, color=YELLOW, italic=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — Backend
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Backend — Flask + MQTT + SQLite",
             "Python server that bridges hardware events to the web dashboard")

bullet_card(sl, Inches(0.38), Inches(1.5), Inches(4.0), Inches(5.5),
    "Key Files", [
        "app.py         — app factory, starts services",
        "models.py      — DB models (5 tables)",
        "alert_engine.py — core business logic",
        "mqtt_listener.py — MQTT subscriber thread",
        "routes/alerts.py — acknowledge / resolve",
        "routes/rooms.py  — room & circuit CRUD",
        "routes/reports.py — PDF / Excel export",
    ], ACCENT, bullet_size=12, icon="▪")

bullet_card(sl, Inches(4.55), Inches(1.5), Inches(4.0), Inches(2.6),
    "Alert Engine Logic", [
        "ON → TRIPPED  : create Alert, emit new_alert",
        "TRIPPED → ON  : auto-resolve if setting enabled",
        "New ESP32 seen: auto-create Room + Circuits",
        "No heartbeat >60s: create Offline warning",
    ], GREEN, bullet_size=12)

bullet_card(sl, Inches(4.55), Inches(4.25), Inches(4.0), Inches(2.75),
    "Database Tables", [
        "rooms          — id, floor, name",
        "circuit_breakers — label, status, name",
        "alerts          — severity, status, timestamps",
        "users           — email, role, floor_assignments",
        "settings        — key-value config store",
    ], ACCENT2, bullet_size=12, icon="▪")

bullet_card(sl, Inches(8.72), Inches(1.5), Inches(4.23), Inches(5.5),
    "API Endpoints", [
        "POST /api/auth/login",
        "GET  /api/rooms",
        "GET  /api/rooms/:id",
        "PATCH /api/rooms/:id",
        "GET  /api/alerts",
        "PATCH /api/alerts/:id/acknowledge",
        "PATCH /api/alerts/:id/resolve",
        "GET  /api/reports/events",
        "GET  /api/reports/export?format=pdf",
        "PATCH /api/settings",
        "POST /api/settings/resolve-all",
    ], YELLOW, bullet_size=11, icon="▪")


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — Frontend
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Frontend — React + Socket.IO Dashboard",
             "Single-page app with real-time updates and role-based access")

components = [
    (ACCENT,  "Dashboard",       "Summary cards, floor-grid room map, recent alerts list"),
    (ACCENT,  "Room List",       "All rooms with live breaker status and search/filter"),
    (ACCENT,  "Room Detail",     "Per-circuit status with acknowledge and resolve buttons"),
    (GREEN,   "Alert Center",    "Filterable alert list with detail panel and action buttons"),
    (GREEN,   "Reports",         "Paginated event history, charts, PDF/Excel export"),
    (YELLOW,  "Room Management", "Manager: edit room name, floor, circuit labels"),
    (YELLOW,  "Staff",           "Manager: add/edit/delete users, assign floors"),
    (ACCENT2, "Settings",        "Alert severity, auto-resolve, heartbeat timeout config"),
]

col_w = Inches(5.95)
gap   = Inches(0.25)
row_h = Inches(0.72)
y0    = Inches(1.5)

for i, (col, title, desc) in enumerate(components):
    col_idx = i % 2
    row_idx = i // 2
    x = Inches(0.38) + col_idx * (col_w + gap)
    y = y0 + row_idx * (row_h + Inches(0.07))
    card(sl, x, y, col_w, row_h)
    accent_bar(sl, x, y + Inches(0.1), row_h - Inches(0.2), col)
    txt(sl, title, x + Inches(0.2), y + Inches(0.1), Inches(2.0), Inches(0.35),
        size=13, bold=True, color=col)
    txt(sl, desc, x + Inches(0.2), y + Inches(0.4), col_w - Inches(0.3), Inches(0.28),
        size=11, color=LIGHT)

txt(sl, "Real-Time: useSocket() hook maintains a single Socket.IO connection. "
        "All components subscribe to events (new_alert, breaker_update, alert_resolved) — "
        "dashboard updates without any page reload.",
    Inches(0.38), Inches(6.88), Inches(12.57), Inches(0.5),
    size=11, color=MUTED, italic=True)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — Role-Based Access Control
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Role-Based Access Control",
             "Three roles with different permission levels")

roles = [
    (ACCENT,  "Manager",     "Full access to all features including staff management, settings, and resolve-all"),
    (GREEN,   "Technician",  "Can view rooms, alerts, and reports — can acknowledge and resolve individual alerts"),
    (YELLOW,  "Front Desk",  "Read-only access to room status and alert list — cannot take any actions"),
]

role_w = Inches(3.9)
gap    = Inches(0.22)

for i, (col, role, desc) in enumerate(roles):
    x = Inches(0.38) + i * (role_w + gap)
    card(sl, x, Inches(1.5), role_w, Inches(1.5))
    top = sl.shapes.add_shape(1, x, Inches(1.5), role_w, Inches(0.55))
    top.fill.solid(); top.fill.fore_color.rgb = col; top.line.fill.background()
    txt(sl, role, x + Inches(0.15), Inches(1.57), role_w - Inches(0.3),
        Inches(0.42), size=18, bold=True, color=WHITE)
    txt(sl, desc, x + Inches(0.15), Inches(2.1), role_w - Inches(0.3),
        Inches(0.8), size=12, color=LIGHT, wrap=True)

features = [
    ("Feature",                   True,  True,  False),
    ("View room status",          True,  True,  True),
    ("View alerts",               True,  True,  True),
    ("Acknowledge alerts",        True,  True,  False),
    ("Resolve alerts",            True,  True,  False),
    ("Resolve All alerts",        True,  False, False),
    ("Edit room/circuit names",   True,  False, False),
    ("Manage staff accounts",     True,  False, False),
    ("Change system settings",    True,  False, False),
    ("View reports",              True,  True,  False),
    ("Export PDF / Excel",        True,  True,  False),
]

headers_  = ["Feature", "Manager", "Technician", "Front Desk"]
col_xs2   = [Inches(0.4), Inches(5.6), Inches(8.2), Inches(10.8)]
col_ws2   = [Inches(5.1), Inches(2.5), Inches(2.5), Inches(2.3)]
row_h3    = Inches(0.38)
ty        = Inches(3.25)

# Header row
hcard = sl.shapes.add_shape(1, Inches(0.38), ty, Inches(12.57), Inches(0.45))
hcard.fill.solid(); hcard.fill.fore_color.rgb = RGBColor(0x1E, 0x22, 0x35)
hcard.line.fill.background()
for ci, h in enumerate(headers_):
    color = [MUTED, ACCENT, GREEN, YELLOW][ci]
    txt(sl, h, col_xs2[ci], ty + Inches(0.04), col_ws2[ci], Inches(0.38),
        size=12, bold=True, color=color)

for ri, row in enumerate(features):
    ry = ty + Inches(0.47) + ri * row_h3
    if ri % 2 == 0:
        rb = sl.shapes.add_shape(1, Inches(0.38), ry, Inches(12.57), row_h3)
        rb.fill.solid(); rb.fill.fore_color.rgb = RGBColor(0x15, 0x19, 0x22)
        rb.line.fill.background()
    txt(sl, row[0], col_xs2[0], ry + Inches(0.04), col_ws2[0], row_h3 - Inches(0.05),
        size=12, color=LIGHT)
    for ci, val in enumerate(row[1:]):
        mark  = "✔" if val else "✘"
        color = [GREEN, GREEN, GREEN][ci] if val else RED
        txt(sl, mark, col_xs2[ci + 1], ry + Inches(0.04), col_ws2[ci + 1],
            row_h3 - Inches(0.05), size=12, bold=True, color=color,
            align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — Testing
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Testing",
             "Four levels of testing — all results within acceptable range")

test_types = [
    (RED,    "Hardware Testing",    "6.2",
     ["Startup LED flash sequence for all 6 circuits",
      "Button press/release on each GPIO pin",
      "LED turns OFF on trip, ON on reset",
      "Tested using button_test.ino diagnostic sketch"]),
    (YELLOW, "Unit Testing",        "6.3",
     ["pytest suite — 73 tests, all passing",
      "Login, JWT auth, room CRUD, alert API",
      "Staff management (duplicate email = 409)",
      "Room Management permissions per role"]),
    (ACCENT, "Integration Testing", "6.4",
     ["MQTT message → Alert Engine → Socket.IO",
      "Auto-discovery creates Room + Circuits",
      "ESP32 offline → warning alert created",
      "ESP32 online → offline alert auto-resolved"]),
    (GREEN,  "System Testing",      "6.5",
     ["End-to-end: press button → alert on dashboard",
      "Alert response time: 2–5 seconds measured",
      "Auto-resolve tested on breaker reset",
      "Role access verified for all three roles"]),
]

col_w2 = Inches(2.95)
gap2   = Inches(0.16)
y0     = Inches(1.5)
h2     = Inches(5.5)

for i, (col, title, section, bullets) in enumerate(test_types):
    x = Inches(0.38) + i * (col_w2 + gap2)
    card(sl, x, y0, col_w2, h2)
    top = sl.shapes.add_shape(1, x, y0, col_w2, Inches(0.6))
    top.fill.solid(); top.fill.fore_color.rgb = col; top.line.fill.background()
    txt(sl, title, x + Inches(0.15), y0 + Inches(0.1),
        col_w2 - Inches(0.3), Inches(0.42), size=13, bold=True, color=WHITE)
    txt(sl, f"Section {section}", x + Inches(0.15), y0 + Inches(0.68),
        col_w2 - Inches(0.3), Inches(0.3), size=10, color=col, bold=True)
    lines = [f"▸  {b}" for b in bullets]
    multiline(sl, lines, x + Inches(0.15), y0 + Inches(1.05),
              col_w2 - Inches(0.3), h2 - Inches(1.2),
              size=12, color=LIGHT, spacing=1.7)

# Result banner
banner = sl.shapes.add_shape(1, Inches(0.38), Inches(6.95), Inches(12.57), Inches(0.42))
banner.fill.solid(); banner.fill.fore_color.rgb = RGBColor(0x0D, 0x2A, 0x1A)
banner.line.color.rgb = GREEN; banner.line.width = Pt(1)
txt(sl, "✔  73 automated tests passing  ·  Alert response time: 2–5 seconds  ·  All roles verified",
    Inches(0.6), Inches(6.97), Inches(12), Inches(0.38),
    size=13, bold=True, color=GREEN, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — Demo / Live System
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Live Demo",
             "What to expect during the demonstration")

demo_steps = [
    (ACCENT,  "Step 1", "Start the System",
     "Mosquitto broker + Flask backend running\nESP32 powered on and connected to Wi-Fi"),
    (ACCENT,  "Step 2", "Open Dashboard",
     "Login at http://localhost:5000\nRoom status visible — all circuits NORMAL"),
    (GREEN,   "Step 3", "Simulate a Trip",
     "Press a pushbutton on the breadboard\nESP32 detects the GPIO change immediately"),
    (RED,     "Step 4", "Alert Fires",
     "Dashboard receives new_alert via Socket.IO\nAlert appears in real-time — no page refresh"),
    (YELLOW,  "Step 5", "Acknowledge & Resolve",
     "Click Acknowledge to claim the alert\nReset the breaker → alert auto-resolves"),
    (ACCENT2, "Step 6", "View Reports",
     "All events logged with timestamps\nExport history as PDF or Excel"),
]

col_w3 = Inches(3.9)
gap3   = Inches(0.22)
row_h4 = Inches(2.5)

for i, (col, step, title, desc) in enumerate(demo_steps):
    col_i = i % 2
    row_i = i // 2
    x = Inches(0.38) + col_i * (col_w3 * 1.72 + gap3)
    y = Inches(1.5) + row_i * (row_h4 + Inches(0.18))
    cw = col_w3 if col_i == 0 else col_w3 * 2.41
    card(sl, x, y, col_w3 + Inches(2.5) if col_i == 1 else col_w3, row_h4)
    accent_bar(sl, x, y + Inches(0.15), row_h4 - Inches(0.3), col)
    txt(sl, step, x + Inches(0.2), y + Inches(0.12), Inches(1.8), Inches(0.3),
        size=10, bold=True, color=col)
    txt(sl, title, x + Inches(0.2), y + Inches(0.48), Inches(5.5), Inches(0.45),
        size=16, bold=True, color=WHITE)
    multiline(sl, desc.split("\n"), x + Inches(0.2), y + Inches(1.0),
              Inches(5.5), Inches(1.3), size=13, color=LIGHT, spacing=1.5)


# Fix the demo slide layout — simpler 2x3 grid
# (re-draw correctly)
sl = prs.slides[-1]
# Clear and redo with proper 2-column grid
for shape in list(sl.shapes):
    sp = shape._element
    sp.getparent().remove(sp)

bg2 = sl.shapes.add_shape(1, 0, 0, SLIDE_W, SLIDE_H)
bg2.fill.solid(); bg2.fill.fore_color.rgb = BG_DARK; bg2.line.fill.background()
slide_header(sl, "Live Demo", "What to expect during the demonstration")

col_w5 = Inches(6.1)
gap5   = Inches(0.2)
row_h5 = Inches(1.75)

for i, (col, step, title, desc) in enumerate(demo_steps):
    ci = i % 2
    ri = i // 2
    x  = Inches(0.38) + ci * (col_w5 + gap5)
    y  = Inches(1.45) + ri * (row_h5 + Inches(0.15))
    card(sl, x, y, col_w5, row_h5)
    accent_bar(sl, x, y + Inches(0.1), row_h5 - Inches(0.2), col)
    txt(sl, f"{step} — {title}", x + Inches(0.2), y + Inches(0.12),
        col_w5 - Inches(0.3), Inches(0.42), size=13, bold=True, color=col)
    multiline(sl, desc.split("\n"), x + Inches(0.2), y + Inches(0.58),
              col_w5 - Inches(0.3), row_h5 - Inches(0.7),
              size=12, color=LIGHT, spacing=1.5)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — Conclusion
# ══════════════════════════════════════════════════════════════════════════════
sl = add_slide()
slide_header(sl, "Conclusion", "Objectives achieved — system fully operational")

achieved = [
    (ACCENT,  "Objective 1 — Achieved",
     "ESP32 sensor network monitors 6 circuit breakers per room via "
     "GPIO inputs with 50 ms debounce. Scales to any number of rooms "
     "through auto-discovery."),
    (GREEN,   "Objective 2 — Achieved",
     "Every trip event is logged with timestamp, room, and breaker label. "
     "The Reports page shows top-tripping rooms and circuits, enabling "
     "predictive maintenance decisions."),
    (ACCENT2, "Objective 3 — Achieved",
     "React dashboard delivers alerts in 2–5 seconds via Socket.IO. "
     "Role-based access ensures Manager, Technician, and Front Desk "
     "each see only what they need."),
]

for i, (col, title, desc) in enumerate(achieved):
    y = Inches(1.5) + i * Inches(1.75)
    card(sl, Inches(0.38), y, Inches(12.57), Inches(1.6))
    top = sl.shapes.add_shape(1, Inches(0.38), y, Inches(0.5), Inches(1.6))
    top.fill.solid(); top.fill.fore_color.rgb = col; top.line.fill.background()
    txt(sl, title, Inches(1.05), y + Inches(0.12), Inches(11.5), Inches(0.42),
        size=15, bold=True, color=col)
    txt(sl, desc, Inches(1.05), y + Inches(0.6), Inches(11.5), Inches(0.9),
        size=13, color=LIGHT, wrap=True)

# Final tagline
card_f = sl.shapes.add_shape(1, Inches(0.38), Inches(6.75), Inches(12.57), Inches(0.55))
card_f.fill.solid()
card_f.fill.fore_color.rgb = RGBColor(0x0D, 0x18, 0x2E)
card_f.line.color.rgb = ACCENT; card_f.line.width = Pt(1)
txt(sl, "FuseGuard — affordable, scalable IoT monitoring for any hotel, "
        "from a single room to a full building.",
    Inches(0.6), Inches(6.8), Inches(12), Inches(0.42),
    size=13, color=ACCENT, align=PP_ALIGN.CENTER, italic=True)


# ── Save ─────────────────────────────────────────────────────────────────────
out = os.path.join(os.path.dirname(__file__), "FuseGuard_Presentation.pptx")
prs.save(out)
print(f"Saved: {out}")
