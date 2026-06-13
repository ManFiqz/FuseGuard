"""
Generates FuseGuard_Reference_Guide.docx — a personal quick-reference for setup,
explanation, and operation of the FuseGuard system.
Run from project root:  python docs/generate_reference_guide.py
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin   = Inches(1.2)
    section.right_margin  = Inches(1.0)

BLUE   = RGBColor(0x1F, 0x6F, 0xBF)
DARK   = RGBColor(0x1A, 0x25, 0x35)
GRAY   = RGBColor(0x55, 0x65, 0x75)
GREEN  = RGBColor(0x16, 0xA3, 0x4A)
RED    = RGBColor(0xDC, 0x26, 0x26)
AMBER  = RGBColor(0xD9, 0x7B, 0x06)
BODY_FONT = 'Calibri'
CODE_FONT = 'Courier New'

# ── Helpers ───────────────────────────────────────────────────────────────────
def _shade_cell(cell, hex_color):
    """Apply a background fill to a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text.upper())
    run.font.name  = BODY_FONT
    run.font.size  = Pt(13)
    run.font.bold  = True
    run.font.color.rgb = BLUE
    # bottom border
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '1F6FBF')
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run(text)
    run.font.name  = BODY_FONT
    run.font.size  = Pt(11)
    run.font.bold  = True
    run.font.color.rgb = DARK
    return p

def body(text, bold=False, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(10.5)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    return p

def bullet(text, sub=False):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    if sub:
        p.paragraph_format.left_indent = Cm(1.5)
    run = p.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(10.5)
    return p

def code(text):
    """Monospaced code block with light gray shading."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.left_indent  = Cm(0.5)
    run = p.add_run(text)
    run.font.name = CODE_FONT
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x1A, 0x25, 0x35)
    # gray background via paragraph shading
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'E8ECF0')
    pPr.append(shd)
    return p

def note(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.left_indent  = Cm(0.5)
    run = p.add_run('NOTE  ')
    run.font.name = BODY_FONT
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = AMBER
    run2 = p.add_run(text)
    run2.font.name = BODY_FONT
    run2.font.size = Pt(10)
    run2.font.color.rgb = GRAY
    return p

def table(headers, rows, col_widths=None, hdr_color='1F6FBF'):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    # header row
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = h
        _shade_cell(cell, hdr_color)
        for run in cell.paragraphs[0].runs:
            run.font.name  = BODY_FONT
            run.font.size  = Pt(10)
            run.font.bold  = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # data rows
    for ri, row_data in enumerate(rows):
        for ci, val in enumerate(row_data):
            cell = t.rows[ri + 1].cells[ci]
            cell.text = str(val)
            if ri % 2 == 1:
                _shade_cell(cell, 'F0F4F8')
            for run in cell.paragraphs[0].runs:
                run.font.name = BODY_FONT
                run.font.size = Pt(10)
    # column widths
    if col_widths:
        for ci, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[ci].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t

def page_break():
    doc.add_page_break()

def blank(n=1):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)

# ═══════════════════════════════════════════════════════════════════════════════
# COVER
# ═══════════════════════════════════════════════════════════════════════════════
blank(8)
p = doc.add_paragraph()
r = p.add_run('FUSEGUARD')
r.font.name = BODY_FONT
r.font.size = Pt(32)
r.font.bold = True
r.font.color.rgb = BLUE
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph()
r = p.add_run('Personal Reference Guide')
r.font.name = BODY_FONT
r.font.size = Pt(16)
r.font.color.rgb = GRAY
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

blank(2)

p = doc.add_paragraph()
r = p.add_run('IoT-Based Smart Hotel Room Fuse Box Monitoring System')
r.font.name = BODY_FONT
r.font.size = Pt(12)
r.font.color.rgb = DARK
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

blank(8)

p = doc.add_paragraph()
r = p.add_run('Muhammad Aiman Afiq bin Zainal Fitri')
r.font.name = BODY_FONT
r.font.size = Pt(11)
r.font.color.rgb = GRAY
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 1. SYSTEM OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
h1('1. System Overview')
body(
    'FuseGuard monitors hotel room distribution boards (fuse boxes) in real time. '
    'An ESP32 microcontroller is installed per room. When a Miniature Circuit Breaker '
    '(MCB) trips, the ESP32 detects it via a reed switch (or push-button in the dev '
    'prototype), sends an MQTT message to a local broker, and the Flask backend creates '
    'an alert that appears on the React dashboard instantly via Socket.IO.'
)

h2('Data flow')
body('Button/Reed Switch  →  ESP32 GPIO  →  MQTT (Mosquitto)  →  Flask backend  →  SQLite DB  +  Socket.IO  →  Browser dashboard')

h2('Three-tier architecture')
table(
    ['Layer', 'Component', 'Technology'],
    [
        ['Edge',         'Room node — reads MCB states, sends MQTT',   'ESP32 (Arduino C++), WiFiManager'],
        ['Backend',      'Alert engine, REST API, real-time events',   'Python Flask, SQLAlchemy, Paho-MQTT, Socket.IO'],
        ['Presentation', 'Web dashboard — rooms, alerts, reports',     'React 19, Vite, Axios, Chart.js'],
    ],
    col_widths=[3, 7, 6]
)

h2('Key ports and addresses (development)')
table(
    ['Service', 'Address', 'Notes'],
    [
        ['MQTT Broker (Mosquitto)', '<your-PC-local-IP> : 1883', 'Start first; IP changes per Wi-Fi network'],
        ['Flask Backend',          'http://localhost:5000',      'Start second'],
        ['React Frontend',         'http://localhost:5173',      'Start third'],
        ['ESP32 Config Portal',    '192.168.4.1',                'Only when in setup mode (BOOT held)'],
    ],
    col_widths=[5, 5, 6]
)
note('Run ipconfig to find your current local IP. Update backend/.env and the ESP32 portal whenever you change Wi-Fi networks.')

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 2. NEW INSTALLATION GUIDE
# ═══════════════════════════════════════════════════════════════════════════════
h1('2. New Installation Guide')
body('Follow these steps in order when setting up FuseGuard on a machine for the first time.')

h2('Step 1 — Install prerequisites')
table(
    ['Tool', 'Minimum version', 'How to verify'],
    [
        ['Python 3',    '3.10+', 'python --version'],
        ['Node.js',     '18+',   'node --version'],
        ['Mosquitto',   'Any',   'mosquitto -v'],
        ['Arduino IDE', '2.x',   'Needed to flash ESP32 (or use PlatformIO)'],
    ],
    col_widths=[4, 3.5, 9]
)
note('Install Mosquitto from mosquitto.org. On Windows, check "Install as Windows Service" during setup if you want it to auto-start on boot.')

h2('Step 2 — Create the Mosquitto config file')
body('Create the folder C:\\mosquitto\\ and save a file named fuseguard.conf inside it with these two lines:')
code('listener 1883 0.0.0.0')
code('allow_anonymous true')
note('0.0.0.0 tells Mosquitto to accept connections from any interface on the LAN, not just localhost. This is required so the ESP32 can reach it.')

h2('Step 3 — Install backend Python dependencies')
code('cd backend')
code('pip install -r requirements.txt')
body('If the command fails, try: python -m pip install -r requirements.txt')

h2('Step 4 — Find your local IP address')
body('This IP is the address of your PC on the local Wi-Fi network. The ESP32 and the backend both need it.')
code('ipconfig')
body('Look for IPv4 Address under your Wi-Fi adapter (e.g. 10.196.72.148). Write it down — you will use it in Steps 5 and 7.')
note('This IP changes every time you connect to a different Wi-Fi network. See Section 9 — Moving to a new Wi-Fi location.')

h2('Step 5 — Configure backend/.env')
body('Open backend/.env and set your local IP as the MQTT broker host:')
code('MQTT_BROKER_HOST=<your-local-ip-from-step-4>')
body('Leave all other values at their defaults for development.')

h2('Step 6 — Install frontend Node.js dependencies')
code('cd frontend')
code('npm install')
body('Only needed once (or after pulling new commits that add packages).')

h2('Step 7 — Initialise the database')
code('cd backend')
code('python seed.py')
body('Creates 24 demo rooms, 144 circuit breakers, 3 open sample alerts, and the admin account.')
bullet('Admin login:  muhdaimanafiq@gmail.com  /  admin123')
note('Run seed.py again any time you want a clean slate. Log out and back in afterwards — old JWTs reference stale user IDs.')

h2('Step 8 — Flash ESP32 firmware')
body('Connect the ESP32 via USB, then run:')
code('cd esp32')
code('.\\upload.ps1')
body('The script compiles the firmware and uploads it. The first flash bakes in the factory defaults from config.h. Real credentials are set in the next step via the WiFiManager portal.')

h2('Step 9 — Configure the ESP32 via WiFiManager portal')
body('After flashing (or on any first boot with no saved credentials) the ESP32 creates its own Wi-Fi access point:')
bullet('1.  It broadcasts a network called  FuseGuard-Setup  (no password).')
bullet('2.  Connect your phone or laptop to FuseGuard-Setup.')
bullet('3.  Open a browser and navigate to  192.168.4.1')
bullet('4.  Click Configure WiFi and fill in three fields:')
bullet('    • Wi-Fi SSID — your hotel or home network name', sub=True)
bullet('    • Wi-Fi Password — your network password', sub=True)
bullet('    • MQTT Broker IP — your PC\'s local IP from Step 4 (e.g. 10.196.72.148)', sub=True)
bullet('    • Room ID — a unique identifier for this room, e.g. 101', sub=True)
bullet('5.  Click Save. The ESP32 reboots and connects to your network automatically.')
note('Settings are stored in ESP32 flash (Preferences) and survive power cuts. To change them later: hold the BOOT button for 3 seconds while the ESP32 is running — all 6 LEDs flash 3x to confirm, then the portal reopens.')

h2('Step 10 — Start all services')
body('Open three separate terminal windows and run in this order:', bold=True)
blank()
body('Terminal 1 — Mosquitto (start first):', bold=True)
code('& "C:\\Program Files\\mosquitto\\mosquitto.exe" -c "C:\\mosquitto\\fuseguard.conf" -v')
blank()
body('Terminal 2 — Flask backend:', bold=True)
code('cd backend')
code('python app.py')
body('Wait for: "MQTT listener thread started" and "Running on http://127.0.0.1:5000"')
blank()
body('Terminal 3 — React frontend:', bold=True)
code('cd frontend')
code('npm run dev')
body('Dashboard available at http://localhost:5173')

h2('Step 11 — Verify the installation')
body('1.  Open http://localhost:5173 — log in with admin credentials.')
body('2.  Dashboard should show rooms. Check that the backend terminal shows no errors.')
body('3.  Press any button on the ESP32 — a new alert should appear on the dashboard within 1–2 seconds.')
body('4.  Check Mosquitto terminal — you should see MQTT messages arriving from the ESP32.')
body('5.  Check backend terminal — look for lines like "process_breaker_update room=101".')
note('If no alert appears: confirm that MQTT_BROKER_HOST in backend/.env and the Broker IP saved in the ESP32 portal both match your current local IP. Restart the backend after any .env change.')

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 3. QUICK START
# ═══════════════════════════════════════════════════════════════════════════════
h1('3. Quick Start — Running the Full System')

body('Always start in this order: Mosquitto → Backend → Frontend → ESP32 power on.', bold=True)

h2('Terminal 1 — Mosquitto MQTT broker')
code('& "C:\\Program Files\\mosquitto\\mosquitto.exe" -c "C:\\mosquitto\\fuseguard.conf" -v')
note('Must be running before the backend starts or the backend MQTT listener will time out and exit.')

h2('Terminal 2 — Flask backend')
code('cd backend')
code('python app.py')
body('Expected output includes:')
bullet('"MQTT listener thread started"')
bullet('"Alert repeater thread started"')
bullet('"Running on http://127.0.0.1:5000"')

h2('Terminal 3 — React frontend')
code('cd frontend')
code('npm run dev')
body('Frontend becomes available at http://localhost:5173')
note('Press Ctrl+C to stop. If asked "Terminate batch job (Y/N)?" — type N to keep the terminal session alive, Y to close it fully.')

h2('ESP32')
body('Just plug it in. It connects to Wi-Fi automatically and starts publishing. No action needed unless re-configuring.')

h2('Seeding / resetting the database')
code('cd backend')
code('python seed.py')
body('Wipes existing data and creates: 24 rooms (floors 1–4, rooms 01–06 per floor), 144 circuit breakers (6 per room with default names), 3 demo open alerts, and the admin account.')
bullet('Admin email:     muhdaimanafiq@gmail.com')
bullet('Admin password:  admin123')
note('After reseeding, log out and back in — the old JWT will reference a stale user ID.')

h2('Uploading ESP32 firmware')
code('cd esp32')
code('.\\upload.ps1          # compile + upload')
code('.\\upload.ps1 -monitor # open serial monitor only')

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 4. ESP32 HARDWARE REFERENCE
# ═══════════════════════════════════════════════════════════════════════════════
h1('4. ESP32 Hardware Reference')

h2('Pin mapping — current wiring')
table(
    ['Circuit', 'Label', 'Default Name', 'LED GPIO', 'Button GPIO'],
    [
        ['1', 'B1', 'Lights',   'GPIO 4',  'GPIO 14'],
        ['2', 'B2', 'AC',       'GPIO 5',  'GPIO 27'],
        ['3', 'B3', 'Outlets',  'GPIO 18', 'GPIO 26'],
        ['4', 'B4', 'Bathroom', 'GPIO 19', 'GPIO 25'],
        ['5', 'B5', 'Kitchen',  'GPIO 21', 'GPIO 32'],
        ['6', 'B6', 'Spare',    'GPIO 22', 'GPIO 13'],
    ],
    col_widths=[2, 2.5, 3.5, 3, 3.5]
)

h2('Special pins')
bullet('GPIO 0 — built-in BOOT button. Hold 3 seconds during normal operation to re-open the WiFiManager config portal (LEDs flash 3× as confirmation).')
bullet('All button pins (B1–B6) use INPUT_PULLUP: HIGH = normal, LOW = tripped.')
bullet('All LED pins: HIGH = LED on (normal), LOW = LED off (tripped).')

h2('LED & button logic')
table(
    ['State', 'Button', 'GPIO reading', 'LED', 'MQTT payload'],
    [
        ['MCB normal',  'Not pressed', 'HIGH (pull-up)',    'ON',  '"B1":"ON"'],
        ['MCB tripped', 'Pressed',     'LOW (shorts GND)',  'OFF', '"B1":"TRIPPED"'],
    ],
    col_widths=[3.5, 3, 4, 2.5, 4]
)

h2('First-time configuration (WiFiManager captive portal)')
body('The ESP32 ships no credentials. On first boot (or after factory reset) it creates:')
bullet('Wi-Fi AP:  FuseGuard-Setup  (no password)')
bullet('Portal URL: 192.168.4.1')
body('Connect to the AP, open 192.168.4.1, and fill in:')
bullet('Wi-Fi SSID + password')
bullet('MQTT Broker IP  (local IP of the machine running Mosquitto)')
bullet('Room ID  (e.g. 101, 205)')
body('Settings are saved to ESP32 flash (Preferences) and survive reboots. To change settings without resetting Wi-Fi, hold BOOT for 3 seconds during normal operation.')

h2('Deploying a second room node')
body('Same firmware binary — no changes needed. Flash, power on, connect to FuseGuard-Setup, set a different Room ID (e.g. 102). The backend auto-creates the room and circuits on the first MQTT message.')

h2('Serial monitor output (what to expect)')
code('[OK]    RESTORED → B1      ← button released')
code('[ALERT] TRIPPED  → B2      ← button pressed')
code('  MQTT breakers → {"B1":"ON","B2":"TRIPPED",...}')
code('  MQTT heartbeat sent.     ← every 30 seconds')

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 5. MQTT REFERENCE
# ═══════════════════════════════════════════════════════════════════════════════
h1('5. MQTT Reference')

h2('Broker configuration')
table(
    ['Setting', 'Value'],
    [
        ['Broker host',  '<your PC\'s local IP>  (run ipconfig to find it)'],
        ['Port',         '1883 (no TLS — development only)'],
        ['Config file',  'C:\\mosquitto\\fuseguard.conf'],
        ['Start command','mosquitto.exe -c fuseguard.conf -v'],
    ],
    col_widths=[5, 11]
)

h2('Topic structure')
table(
    ['Topic', 'Direction', 'Published by', 'Description'],
    [
        ['fuseguard/rooms/{roomId}/breakers',   '→ broker', 'ESP32',   'All circuit states on any change'],
        ['fuseguard/rooms/{roomId}/heartbeat',  '→ broker', 'ESP32',   'Alive signal every 30 s'],
        ['fuseguard/rooms/+/breakers',          '← broker', 'Backend', 'Wildcard subscription'],
        ['fuseguard/rooms/+/heartbeat',         '← broker', 'Backend', 'Wildcard subscription'],
    ],
    col_widths=[7, 2.5, 3, 4]
)

h2('Payload examples')
code('Breakers topic:')
code('{"B1":"ON","B2":"TRIPPED","B3":"ON","B4":"ON","B5":"ON","B6":"ON","ts":12345}')
blank()
code('Heartbeat topic:')
code('{"pi_id":"esp32-205","uptime_s":3600,"ts":12345}')

h2('Test MQTT manually (PowerShell)')
body('Replace <broker-ip> with your current local IP (from ipconfig).')
code('# Subscribe to all FuseGuard messages')
code('& "C:\\Program Files\\mosquitto\\mosquitto_sub.exe" -h <broker-ip> -t "fuseguard/#" -v')
blank()
code('# Simulate a trip manually')
code('& "C:\\Program Files\\mosquitto\\mosquitto_pub.exe" -h <broker-ip> `')
code('  -t "fuseguard/rooms/101/breakers" `')
code('  -m \'{"B1":"TRIPPED","B2":"ON","B3":"ON","B4":"ON","B5":"ON","B6":"ON","ts":0}\'')

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 6. BACKEND REFERENCE
# ═══════════════════════════════════════════════════════════════════════════════
h1('6. Backend Reference')

h2('Key files')
table(
    ['File', 'Purpose'],
    [
        ['backend/app.py',                       'App factory, startup: DB init, auto-migration, MQTT listener, Socket.IO'],
        ['backend/models.py',                    'SQLAlchemy models: Room, CircuitBreaker, Alert, Setting, User'],
        ['backend/routes/rooms.py',              'GET /api/rooms, GET /api/rooms/<id>, PATCH /api/rooms/<id>'],
        ['backend/routes/alerts.py',             'GET/POST/PATCH /api/alerts, acknowledge, resolve'],
        ['backend/routes/reports.py',            'Events, top-rooms, top-breakers, weekly trend, export (xlsx/pdf)'],
        ['backend/routes/settings.py',           'GET/PATCH /api/settings, system-info, resolve-all'],
        ['backend/routes/auth.py',               'POST /api/auth/login, /logout, /me'],
        ['backend/routes/staff.py',              'CRUD for staff accounts (manager only)'],
        ['backend/services/alert_engine.py',     'Core logic: process_breaker_update(), auto-discover, create alert'],
        ['backend/services/alert_repeater.py',   'Background thread: re-alerts if breaker stays tripped'],
        ['backend/services/heartbeat_checker.py','Background thread: offline detection from MQTT heartbeats'],
        ['backend/seed.py',                      'Wipe + reseed database with demo data'],
        ['backend/.env',                         'Environment variables: JWT secret, MQTT broker, DB path'],
    ],
    col_widths=[6.5, 10]
)

h2('Important API endpoints')
table(
    ['Method', 'Endpoint', 'Auth', 'Description'],
    [
        ['POST',  '/api/auth/login',              'None',    'Returns JWT access token'],
        ['GET',   '/api/rooms',                   'JWT',     'All rooms with breaker states'],
        ['GET',   '/api/rooms/<id>',              'JWT',     'Single room detail'],
        ['PATCH', '/api/rooms/<id>',              'Manager', 'Rename room / circuits'],
        ['GET',   '/api/alerts',                  'JWT',     'Alert list (status/room filter)'],
        ['POST',  '/api/alerts/<id>/acknowledge', 'JWT',     'Acknowledge an alert'],
        ['POST',  '/api/alerts/<id>/resolve',     'JWT',     'Resolve an alert'],
        ['GET',   '/api/reports/events',          'JWT',     'Paginated alert ledger'],
        ['GET',   '/api/reports/top-rooms',       'JWT',     'Rooms ranked by trip count'],
        ['GET',   '/api/reports/weekly',          'JWT',     'Trip counts per day (7 days)'],
        ['GET',   '/api/reports/export?format=xlsx', 'JWT',  'Download Excel report'],
        ['GET',   '/api/reports/export?format=pdf',  'JWT',  'Download PDF report'],
        ['GET',   '/api/settings',                'JWT',     'Read all settings'],
        ['PATCH', '/api/settings',                'Manager', 'Update settings'],
        ['POST',  '/api/dev/simulate',            'None',    'Inject a fake breaker event (dev only)'],
    ],
    col_widths=[1.8, 6.5, 2.5, 6]
)

h2('Simulate a trip without hardware (PowerShell)')
code('Invoke-RestMethod -Method POST -Uri "http://localhost:5000/api/dev/simulate" `')
code('  -ContentType "application/json" `')
code('  -Body \'{"room_id":"101","breaker":"B1","status":"TRIPPED"}\'')

h2('.env variables')
table(
    ['Variable', 'Example value', 'Purpose'],
    [
        ['JWT_SECRET_KEY',       'change-me-in-production', 'Signs JWT tokens'],
        ['MQTT_BROKER_HOST',     '<your-local-ip>',         'Mosquitto IP — update when changing Wi-Fi'],
        ['MQTT_BROKER_PORT',     '1883',                    'Mosquitto port'],
        ['DATABASE_URL',         'sqlite:///fuseguard.db',  'DB path (SQLite dev)'],
        ['FLASK_ENV',            'development',             'Enables debug mode'],
    ],
    col_widths=[5, 5, 7]
)

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 7. DATABASE REFERENCE
# ═══════════════════════════════════════════════════════════════════════════════
h1('7. Database Reference')

body('SQLite file lives at backend/instance/fuseguard.db (created automatically on first run).')

h2('Tables')
table(
    ['Table', 'Key columns', 'Notes'],
    [
        ['rooms',            'id, name, floor, status, last_updated',                              '24 rooms seeded (floors 1–4)'],
        ['circuit_breakers', 'id, room_id, label (B1–B6), name, status (ON/TRIPPED)',              '6 per room = 144 total; name column stores friendly label'],
        ['alerts',           'id, room_id, breaker_label, severity, title, status, created_at',    'status: open → acknowledged → resolved'],
        ['settings',         'key (PK), value, updated_at',                                        'key-value store for system config'],
        ['users',            'id, name, email, password_hash, role, floors',                       'role: manager / technician / frontdesk'],
    ],
    col_widths=[4, 7.5, 5]
)

h2('Alert severity levels')
table(
    ['Severity', 'Colour', 'When created'],
    [
        ['critical', 'Red',   'Breaker trip — configurable in Settings (default)'],
        ['warning',  'Amber', 'Room node offline (ESP32 heartbeat timeout)'],
        ['info',     'Blue',  'Lower-urgency trip if severity set to Info in Settings'],
    ],
    col_widths=[3, 3, 10.5]
)

h2('Circuit naming')
body(
    'The name column on circuit_breakers stores the friendly label. '
    'If blank, the dashboard falls back to the label (B1, B2 ...). '
    'Default names set by seed.py:'
)
table(
    ['Label', 'Default name'],
    [['B1','Lights'],['B2','AC'],['B3','Outlets'],['B4','Bathroom'],['B5','Kitchen'],['B6','Spare']],
    col_widths=[4, 12]
)
body('Names can be changed at runtime via Room Management in the dashboard (manager only).')

h2('Auto-migration')
body(
    'On startup, app.py checks whether the name column exists on circuit_breakers. '
    'If not (older DB), it runs ALTER TABLE to add it without re-seeding. '
    'Safe to restart the backend on any database version.'
)

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 8. WEB DASHBOARD REFERENCE
# ═══════════════════════════════════════════════════════════════════════════════
h1('8. Web Dashboard Reference')

h2('User roles')
table(
    ['Role', 'Can do', 'Cannot do'],
    [
        ['manager',     'Everything — alerts, rooms, reports, settings, staff, room management', '—'],
        ['technician',  'View all rooms, acknowledge and resolve alerts, view reports',           'Settings, Staff, Room Management'],
        ['frontdesk',   'View rooms and alerts (read-only)',                                     'Acknowledge, Resolve, Settings, Staff, Room Management'],
    ],
    col_widths=[3, 8.5, 5]
)

h2('Pages')
table(
    ['Page', 'URL', 'Who can access', 'What it shows'],
    [
        ['Dashboard',       '/',                 'All',     'Summary tiles, floor grid, recent alerts — live via Socket.IO'],
        ['Room List',       '/rooms',            'All',     'All rooms with status and breaker pills; filter by floor/status/search'],
        ['Room Detail',     '/rooms/<id>',       'All',     'Breaker panel, open alerts, alert history; Resolve All (not frontdesk)'],
        ['Alert Center',    '/alerts',           'All',     'Alert list + detail panel; frontdesk view-only'],
        ['Reports',         '/reports',          'All',     'Weekly trend chart, most affected rooms/breakers, event ledger, export'],
        ['Room Management', '/room-management',  'Manager', 'Edit room names, floor numbers, circuit names per room'],
        ['Settings',        '/settings',         'Manager', 'Alert behaviour, heartbeat timeout, system info, resolve-all'],
        ['Staff',           '/staff',            'Manager', 'Add, edit, delete staff accounts'],
    ],
    col_widths=[4, 4.5, 3, 6]
)

h2('Real-time events (Socket.IO)')
table(
    ['Event', 'Triggered by', 'Dashboard effect'],
    [
        ['breaker_update', 'Any circuit state change',      'Room list pill + room detail card updates; dashboard floor grid updates; summary refreshes'],
        ['new_alert',      'Breaker trips',                 'New row in Alert Center; badge count +1; dashboard recent alerts'],
        ['alert_resolved', 'Alert resolved/auto-resolved',  'Alert row removed from open list; badge count −1'],
        ['new_room',       'Auto-discovery of new ESP32',   'New row appears in Room List without page refresh'],
    ],
    col_widths=[3.5, 4.5, 9]
)

h2('Settings explained')
table(
    ['Setting', 'Default', 'What it does'],
    [
        ['Trip Alert Severity',         'critical',  'Severity stamp on new trip alerts (critical / warning / info)'],
        ['Auto-Resolve on Reset',       'true',      'If true: alert resolves automatically when button is released. If false: staff must manually resolve via dashboard.'],
        ['Re-Alert Interval (minutes)', '0',         '0 = disabled. If > 0, re-creates alert if breaker stays tripped after N minutes.'],
        ['Heartbeat Timeout (seconds)', '60',        'How long before a silent ESP32 triggers a "Room Node Offline" warning alert.'],
        ['Alert on Pi Offline',         'true',      'Toggle whether heartbeat timeouts create alerts at all.'],
    ],
    col_widths=[5, 2.5, 9]
)

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 9. COMMON SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════════
h1('9. Common Scenarios')

h2('Demo flow (showing the system to someone)')
body('1. Start all three services (Mosquitto → Backend → Frontend).')
body('2. Open http://localhost:5173 and log in as manager.')
body('3. Press any button on the ESP32. Watch the alert appear on the dashboard instantly.')
body('4. Open Alert Center — click the alert, click Acknowledge, then Resolve.')
body('5. To show the serial monitor at the same time:')
code('   cd esp32 && .\\upload.ps1 -monitor')
body('6. To simulate without hardware (PowerShell):')
code('   Invoke-RestMethod -Method POST -Uri "http://localhost:5000/api/dev/simulate" `')
code('     -ContentType "application/json" `')
code('     -Body \'{"room_id":"101","breaker":"B1","status":"TRIPPED"}\'')

h2('Moving to a new Wi-Fi location')
body('The machine IP changes on every new network. Two things must be updated:')
bullet('1.  Find your new IP — run ipconfig, look for IPv4 Address under Wi-Fi adapter.')
bullet('2.  Update backend/.env — set MQTT_BROKER_HOST to the new IP.')
bullet('3.  Restart the backend (python app.py) so it picks up the new value.')
bullet('4.  Reconfigure the ESP32 — hold BOOT for 3 seconds, connect to FuseGuard-Setup, open 192.168.4.1, update the Broker IP field, click Save.')
note('Mosquitto config (C:\\mosquitto\\fuseguard.conf) uses 0.0.0.0 and does NOT need changing between networks.')

h2('Setting up a new room (second ESP32)')
body('1. Flash the same firmware binary (no changes).')
body('2. Power on the ESP32 — it starts FuseGuard-Setup AP.')
body('3. Connect phone/laptop to FuseGuard-Setup, open 192.168.4.1.')
body('4. Enter Wi-Fi credentials, Broker IP, and a new Room ID (e.g. 102).')
body('5. Save. ESP32 reboots and starts publishing.')
body('6. Within seconds, Room 102 appears automatically in the Room List.')
note('No backend or database changes needed — auto-discovery handles everything.')

h2('Reconfiguring an existing ESP32 (new room ID or new broker IP)')
body('Hold the BOOT button (GPIO 0) for 3 seconds while the ESP32 is running.')
body('All 6 LEDs flash 3× to confirm. The captive portal opens on FuseGuard-Setup.')
body('Connect and update the values. ESP32 saves and reconnects.')

h2('Mosquitto stopped mid-session')
body('Restart Mosquitto first, then restart the backend (the MQTT listener thread exits on connection failure).')
body('The ESP32 reconnects automatically — no reflash needed.')
body('After restart, expect slightly variable alert latency for ~1–2 minutes while PubSubClient stabilises.')

h2('Reseed after testing (clean slate)')
code('cd backend && python seed.py')
body('Then log out of the browser and log back in (localStorage holds stale user ID otherwise).')

h2('Checking what the ESP32 is sending')
body('Replace <broker-ip> with your current local IP:')
code('& "C:\\Program Files\\mosquitto\\mosquitto_sub.exe" -h <broker-ip> -t "fuseguard/#" -v')
body('Press buttons — you will see the raw JSON payload for each circuit change.')

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 10. TROUBLESHOOTING
# ═══════════════════════════════════════════════════════════════════════════════
h1('10. Troubleshooting')

table(
    ['Symptom', 'Likely cause', 'Fix'],
    [
        ['Backend exits immediately on startup',
         'Mosquitto not running — MQTT listener times out',
         'Start Mosquitto first, then restart backend'],
        ['LED on ESP32 not responding to button',
         'Wiring issue — button GND wire missing or LED resistor loose',
         'Check all GND wires on button legs; check LED polarity and resistor'],
        ['Button press visible in serial monitor but no alert on dashboard',
         'Backend MQTT not connected; check backend terminal for MQTT errors',
         'Restart backend. Confirm Mosquitto is running and broker IP matches'],
        ['Alert appears but stays "open" after button released',
         'Auto-Resolve on Reset is set to false in Settings',
         'Set Auto-Resolve to true in Settings, or manually resolve via dashboard'],
        ['"You" label on Staff page points to wrong account',
         'localStorage has stale user ID after reseed (SQLite IDs did not reset)',
         'Log out and log back in to refresh the token'],
        ['Frontend shows "Failed to load dashboard data"',
         'Backend is not running or returned a non-200 response',
         'Check Terminal 2; restart backend'],
        ['npm run dev fails with module not found',
         'Node modules not installed in frontend/',
         'cd frontend && npm install'],
        ['pip install fails with psycopg2 build error',
         'psycopg2-binary was in requirements.txt (now removed)',
         'Pull latest; psycopg2 was removed from requirements.txt'],
        ['Resolve All button not visible as frontdesk',
         'Correct — by design. Frontdesk role is read-only',
         'Log in as manager or technician to resolve alerts'],
        ['No alerts after moving to new Wi-Fi',
         'MQTT_BROKER_HOST in .env or ESP32 portal still has old IP',
         'Update .env, restart backend, reconfigure ESP32 portal with new IP'],
    ],
    col_widths=[5, 5.5, 6]
)

page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 11. QUICK REFERENCE CARD
# ═══════════════════════════════════════════════════════════════════════════════
h1('11. Quick Reference Card')

h2('Default credentials')
table(
    ['Account', 'Email', 'Password', 'Role'],
    [
        ['Admin (you)', 'muhdaimanafiq@gmail.com', 'admin123', 'manager'],
        ['Test tech',   'tech@hotel.com',           'password123', 'technician'],
        ['Test desk',   'desk@hotel.com',           'password123', 'frontdesk'],
    ],
    col_widths=[4, 6, 4, 3.5]
)

h2('Startup command sequence')
table(
    ['Order', 'Command', 'Terminal'],
    [
        ['1', '& "C:\\Program Files\\mosquitto\\mosquitto.exe" -c "C:\\mosquitto\\fuseguard.conf" -v', '1'],
        ['2', 'cd backend && python app.py',   '2'],
        ['3', 'cd frontend && npm run dev',    '3'],
        ['4', 'ESP32 — just plug in USB',      '—'],
    ],
    col_widths=[1.5, 13, 2]
)

h2('ESP32 pin summary')
table(
    ['Circuit', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6'],
    [
        ['LED GPIO',    '4',  '5',  '18', '19', '21', '22'],
        ['Button GPIO', '14', '27', '26', '25', '33', '32'],
    ],
    col_widths=[4, 2, 2, 2, 2, 2, 2]
)

h2('MQTT broker')
table(
    ['Host', 'Port', 'Config file', 'Test subscribe'],
    [['<your-local-ip>', '1883', 'C:\\mosquitto\\fuseguard.conf', 'mosquitto_sub -h <your-local-ip> -t "fuseguard/#" -v']],
    col_widths=[4, 2, 5, 6.5]
)
note('Run ipconfig to find your local IP. Update backend/.env and the ESP32 portal whenever you switch Wi-Fi networks.')

h2('Important URLs')
table(
    ['URL', 'What'],
    [
        ['http://localhost:5173',           'Dashboard login'],
        ['http://localhost:5000/api/rooms', 'Backend API (JSON)'],
        ['192.168.4.1',                     'ESP32 config portal (when in setup mode)'],
    ],
    col_widths=[6, 11]
)

# ═══════════════════════════════════════════════════════════════════════════════
# SAVE
# ═══════════════════════════════════════════════════════════════════════════════
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'FuseGuard_Reference_Guide.docx')
doc.save(out)
print(f'Saved: {out}')
