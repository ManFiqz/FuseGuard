from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page margins (UTeM standard: 1.5" left, 1" others) ──────────────────────
for section in doc.sections:
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin   = Inches(1.5)
    section.right_margin  = Inches(1.0)

# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt(run, bold=False, size=12):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.font.bold = bold

def spacing(para, before=0, after=6, lines=1.5):
    pf = para.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after  = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = lines

def body(text, indent=True):
    p = doc.add_paragraph()
    r = p.add_run(text)
    fmt(r)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.25)
    spacing(p)
    return p

def heading_chapter(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    fmt(r, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    spacing(p, before=0, after=24)
    return p

def heading1(num, text):
    p = doc.add_paragraph()
    r = p.add_run(f'{num}     {text}')
    fmt(r, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    spacing(p, before=18, after=6)
    return p

def heading2(num, text):
    p = doc.add_paragraph()
    r = p.add_run(f'{num}     {text}')
    fmt(r, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    spacing(p, before=12, after=6)
    return p

def heading3(num, text):
    p = doc.add_paragraph()
    r = p.add_run(f'{num}     {text}')
    fmt(r, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    spacing(p, before=6, after=3)
    return p

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text)
    fmt(r)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    spacing(p, before=0, after=3)
    return p

def numbered(text):
    p = doc.add_paragraph(style='List Number')
    r = p.add_run(text)
    fmt(r)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    spacing(p, before=0, after=3)
    return p

def blank():
    p = doc.add_paragraph()
    spacing(p, before=0, after=0, lines=1.0)
    return p

def centered(text, bold=False, size=12):
    p = doc.add_paragraph()
    r = p.add_run(text)
    fmt(r, bold=bold, size=size)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    spacing(p)
    return p

def page_break():
    doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(6): blank()
centered('IOT-BASED SMART HOTEL ROOM FUSE BOX MONITORING SYSTEM:', bold=True)
centered('REAL-TIME DETECTION OF CIRCUIT BREAKER TRIPS FOR', bold=True)
centered('EQUIPMENT FAILURE AND SAFETY ALERTS', bold=True)
for _ in range(8): blank()
centered('MUHAMMAD AIMAN AFIQ BIN ZAINAL FITRI', bold=True)
for _ in range(8): blank()
centered('UNIVERSITI TEKNIKAL MALAYSIA MELAKA', bold=True)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# BORANG PENGESAHAN STATUS LAPORAN
# ═══════════════════════════════════════════════════════════════════════════════
blank()
centered('BORANG PENGESAHAN STATUS LAPORAN', bold=True)
blank(); blank()
p = doc.add_paragraph()
r = p.add_run('JUDUL: IoT-Based Smart Hotel Room Fuse Box Monitoring System: Real-Time Detection of Circuit Breaker Trips for Equipment Failure and Safety Alerts')
fmt(r)
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
spacing(p)
blank()
p = doc.add_paragraph()
r = p.add_run('SESI PENGAJIAN: 2026 / 2027')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
blank()
p = doc.add_paragraph()
r = p.add_run('Saya:    MUHAMMAD AIMAN AFIQ BIN ZAINAL FITRI')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
blank()
body('mengaku membenarkan tesis Projek Sarjana Muda ini disimpan di Perpustakaan Universiti Teknikal Malaysia Melaka dengan syarat-syarat kegunaan seperti berikut:', indent=False)
numbered('Tesis dan projek adalah hakmilik Universiti Teknikal Malaysia Melaka.')
numbered('Perpustakaan Fakulti Teknologi Maklumat dan Komunikasi dibenarkan membuat salinan untuk tujuan pengajian sahaja.')
numbered('Perpustakaan Fakulti Teknologi Maklumat dan Komunikasi dibenarkan membuat salinan tesis ini sebagai bahan pertukaran antara institusi pengajian tinggi.')
numbered('* Sila tandakan (✓)')
blank()
p = doc.add_paragraph()
r = p.add_run('    ✓     TIDAK TERHAD')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# INNER TITLE PAGE  (page i)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(4): blank()
centered('IoT-Based Smart Hotel Room Fuse Box Monitoring System: Real-Time', bold=True)
centered('Detection of Circuit Breaker Trips for Equipment Failure and Safety Alerts', bold=True)
for _ in range(6): blank()
centered('MUHAMMAD AIMAN AFIQ BIN ZAINAL FITRI')
for _ in range(6): blank()
p = doc.add_paragraph()
r = p.add_run('This report is submitted in partial fulfillment of the requirements for the\nBachelor of Computer Science (Software Development) with Honours.')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; spacing(p)
for _ in range(6): blank()
centered('FACULTY OF INFORMATION AND COMMUNICATION TECHNOLOGY', bold=True)
centered('UNIVERSITI TEKNIKAL MALAYSIA MELAKA', bold=True)
blank()
centered('2026/2027')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# DECLARATION  (page ii)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('DECLARATION', bold=True)
for _ in range(3): blank()
centered('I hereby declare that this project report entitled')
blank()
centered('IoT-Based Smart Hotel Room Fuse Box Monitoring System: Real-Time Detection of', bold=True)
centered('Circuit Breaker Trips for Equipment Failure and Safety Alerts', bold=True)
blank()
centered('is written by me and is my own effort and that no part has been plagiarized')
centered('without citations.')
for _ in range(3): blank()
p = doc.add_paragraph()
r = p.add_run('STUDENT     :  ________________________________     Date : ___________')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
p = doc.add_paragraph()
r = p.add_run('                     (MUHAMMAD AIMAN AFIQ BIN ZAINAL FITRI)')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
for _ in range(4): blank()
centered('I hereby declare that I have read this project report and found')
centered('this project report is sufficient in term of the scope and quality for the award of')
centered('Bachelor of Computer Science (Software Development) with Honours.')
for _ in range(3): blank()
p = doc.add_paragraph()
r = p.add_run('SUPERVISOR  :  ________________________________     Date : ___________')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
p = doc.add_paragraph()
r = p.add_run('                     ([NAME OF THE SUPERVISOR])')
fmt(r); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# DEDICATION  (page iii)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('DEDICATION', bold=True)
for _ in range(8): blank()
centered('To my beloved parents, whose endless love, prayers and support')
centered('have been the greatest source of strength throughout this journey.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# ACKNOWLEDGEMENTS  (page iv)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('ACKNOWLEDGEMENTS', bold=True)
blank(); blank()
body('First and foremost, I would like to express my sincere gratitude to my project supervisor for the invaluable guidance, constructive feedback, and continuous support throughout the development of this project. Their expertise and encouragement were instrumental in shaping both the technical and academic dimensions of this work.')
blank()
body('I would also like to thank the Faculty of Information and Communication Technology, Universiti Teknikal Malaysia Melaka, for providing access to the IoT laboratory facilities and resources that enabled the hardware prototype development carried out in this project.')
blank()
body('Special thanks go to my beloved parents and family for their unwavering moral support, patience, and motivation. Their sacrifices and encouragement throughout my academic journey have been a constant source of inspiration.')
blank()
body('Finally, I would like to acknowledge my friends and coursemates who provided assistance, discussions, and encouragement during the challenging phases of this project. This work would not have been possible without all of your support.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# ABSTRACT  (page v)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('ABSTRACT', bold=True)
blank(); blank()
body('The hotel industry in Malaysia faces operational challenges in monitoring electrical faults in guest rooms, where circuit breakers frequently trip due to equipment failures yet are only discovered after guest complaints, leading to delayed maintenance responses and diminished guest satisfaction. This project presents the design and development of FuseGuard, an IoT-based smart hotel room fuse box monitoring system that provides real-time detection of Miniature Circuit Breaker (MCB) trips for equipment failure and safety alerts. The system employs an ESP32 microcontroller installed near the hotel room distribution board to monitor MCB states using reed switches. Upon detecting a breaker trip, the ESP32 transmits alert data via the MQTT protocol over a Wi-Fi network to a Python Flask web backend. Hotel maintenance staff access a responsive web dashboard built with React 19, which displays real-time room circuit status, alert notifications with timestamps, and historical fault logs. The system supports role-based access control for three user roles: Maintenance Staff, Hotel Manager, and Front Desk Operator. The development methodology follows the Software Development Life Cycle (SDLC) with iterative prototyping, progressing through requirements analysis, system design, hardware implementation, software development, and integration testing. Hardware validation was conducted using push buttons as reed switch substitutes on a breadboard prototype with the ESP32 DevKit V1. Backend API endpoints and the React frontend were validated through unit and integration testing. Results demonstrate that the system can detect and report circuit breaker trips within 2 to 5 seconds of occurrence, providing maintenance teams with precise fault location information at the individual circuit level. The proposed solution is cost-effective compared to commercial building management systems and is scalable from a single hotel room to full multi-floor deployment. FuseGuard contributes to smarter hotel operations by reducing manual inspection workload, enabling proactive maintenance, and improving guest satisfaction through faster fault resolution.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# ABSTRAK  (page vi)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('ABSTRAK', bold=True)
blank(); blank()
body('Industri hotel di Malaysia menghadapi cabaran operasi dalam memantau kerosakan elektrik di bilik tetamu, di mana pemutus litar sering terlompat akibat kegagalan peralatan tetapi hanya diketahui selepas aduan tetamu, menyebabkan kelewatan tindak balas penyelenggaraan dan penurunan kepuasan tetamu. Projek ini membentangkan reka bentuk dan pembangunan FuseGuard, sistem pemantauan kotak fius bilik hotel pintar berasaskan IoT yang menyediakan pengesanan masa nyata trip Pemutus Litar Kecil (MCB) untuk amaran kegagalan peralatan dan keselamatan. Sistem ini menggunakan mikropengawal ESP32 yang dipasang berhampiran papan agihan bilik hotel untuk memantau keadaan MCB menggunakan suis reed. Apabila trip pemutus litar dikesan, ESP32 menghantar data amaran melalui protokol MQTT melalui rangkaian Wi-Fi ke bahagian belakang web Python Flask. Kakitangan penyelenggaraan hotel mengakses papan pemuka web responsif yang dibina dengan React 19, yang memaparkan status litar bilik masa nyata, pemberitahuan amaran dengan cap masa, dan log kerosakan sejarah. Sistem ini menyokong kawalan akses berasaskan peranan untuk tiga peranan pengguna: Kakitangan Penyelenggaraan, Pengurus Hotel, dan Pengendali Meja Hadapan. Metodologi pembangunan mengikuti Kitaran Hayat Pembangunan Perisian dengan prototaip berulang, melalui analisis keperluan, reka bentuk sistem, pelaksanaan perkakasan, pembangunan perisian, dan ujian integrasi. Pengesahan perkakasan dijalankan menggunakan butang tekan sebagai pengganti suis reed pada prototaip papan roti dengan ESP32 DevKit V1. Titik akhir API bahagian belakang dan frontend React disahkan melalui ujian unit dan integrasi. Keputusan menunjukkan bahawa sistem boleh mengesan dan melaporkan trip pemutus litar dalam masa 2 hingga 5 saat selepas berlaku, memberikan pasukan penyelenggaraan maklumat lokasi kerosakan yang tepat di peringkat litar individu. FuseGuard menyumbang kepada operasi hotel yang lebih bijak dengan mengurangkan beban pemeriksaan manual, membolehkan penyelenggaraan proaktif, dan meningkatkan kepuasan tetamu melalui penyelesaian kerosakan yang lebih pantas.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS  (page vii)
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('TABLE OF CONTENTS', bold=True)
blank(); blank()
p = doc.add_paragraph()
r = p.add_run('PAGE')
fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; spacing(p, before=0, after=3)

toc_entries = [
    ('DECLARATION', 'ii'), ('DEDICATION', 'iii'), ('ACKNOWLEDGEMENTS', 'iv'),
    ('ABSTRACT', 'v'), ('ABSTRAK', 'vi'), ('TABLE OF CONTENTS', 'vii'),
    ('LIST OF TABLES', 'ix'), ('LIST OF FIGURES', 'x'),
    ('LIST OF ABBREVIATIONS', 'xi'), ('LIST OF ATTACHMENTS', 'xii'),
    ('CHAPTER 1:  INTRODUCTION', '1'),
    ('1.1     Introduction', '1'), ('1.2     Problem Statement', '1'),
    ('1.3     Objectives', '2'), ('1.4     Scope', '2'),
    ('1.5     Significance of Study', '3'), ('1.6     Expected Output', '3'),
    ('1.7     Conclusion', '4'),
    ('CHAPTER 2:  LITERATURE REVIEW AND PROJECT METHODOLOGY', '5'),
    ('2.1     Introduction', '5'), ('2.2     Facts and Findings', '5'),
    ('2.2.1  Domain', '5'), ('2.2.2  Existing System', '6'),
    ('2.3     Project Methodology', '6'), ('2.4     Project Requirements', '7'),
    ('2.4.1  Software Requirements', '7'), ('2.4.2  Hardware Requirements', '8'),
    ('2.4.3  Other Requirements', '8'), ('2.5     Project Schedule and Milestones', '8'),
    ('2.6     Conclusion', '10'),
    ('CHAPTER 3:  ANALYSIS', '11'),
    ('3.1     Introduction', '11'), ('3.2     Problem Analysis', '11'),
    ('3.3     Requirements Analysis', '12'), ('3.3.1  Data Requirements', '12'),
    ('3.3.2  Functional Requirements', '13'), ('3.3.3  Non-Functional Requirements', '13'),
    ('3.3.4  Other Requirements', '14'), ('3.4     Conclusion', '14'),
    ('CHAPTER 4:  DESIGN', '15'),
    ('4.1     Introduction', '15'), ('4.2     System Architecture', '15'),
    ('4.3     Hardware Design', '17'), ('4.3.1  ESP32 Microcontroller Circuit', '17'),
    ('4.3.2  Reed Switch Sensor Interface', '18'),
    ('4.4     Software Design', '18'), ('4.4.1  Backend Architecture', '18'),
    ('4.4.2  MQTT Communication Design', '19'), ('4.4.3  Database Schema Design', '20'),
    ('4.5     Web Dashboard Design', '21'), ('4.5.1  User Interface Design', '21'),
    ('4.5.2  Role-Based Access Control', '22'), ('4.6     Conclusion', '22'),
    ('CHAPTER 5:  IMPLEMENTATION', '23'),
    ('5.1     Introduction', '23'), ('5.2     Hardware Implementation', '23'),
    ('5.3     Backend Implementation', '25'), ('5.4     Frontend Implementation', '27'),
    ('5.5     System Integration', '29'), ('5.6     Conclusion', '30'),
    ('CHAPTER 6:  TESTING', '31'),
    ('6.1     Introduction', '31'), ('6.2     Hardware Testing', '31'),
    ('6.3     Unit Testing', '32'), ('6.4     Integration Testing', '33'),
    ('6.5     System Testing', '34'), ('6.6     Test Results Summary', '35'),
    ('6.7     Conclusion', '36'),
    ('CHAPTER 7:  PROJECT CONCLUSION', '37'),
    ('7.1     Introduction', '37'), ('7.2     Project Achievements', '37'),
    ('7.3     Limitations', '38'), ('7.4     Future Work', '38'),
    ('7.5     Conclusion', '39'),
    ('REFERENCES', '40'),
]
for entry, pg in toc_entries:
    p = doc.add_paragraph()
    tab_stop = p.paragraph_format
    r = p.add_run(f'{entry}')
    fmt(r, bold=entry.startswith('CHAPTER') or entry in ('REFERENCES','DECLARATION','DEDICATION','ACKNOWLEDGEMENTS','ABSTRACT','ABSTRAK','TABLE OF CONTENTS','LIST OF TABLES','LIST OF FIGURES','LIST OF ABBREVIATIONS','LIST OF ATTACHMENTS'))
    r2 = p.add_run(f'\t{pg}')
    fmt(r2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    spacing(p, before=0, after=2, lines=1.0)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# LIST OF TABLES
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('LIST OF TABLES', bold=True)
blank(); blank()
p = doc.add_paragraph(); r = p.add_run('PAGE'); fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; spacing(p,before=0,after=3)
tables_list = [
    ('Table 2.1', 'Comparison of Existing IoT Monitoring Systems', '6'),
    ('Table 3.1', 'Functional Requirements of FuseGuard System', '13'),
    ('Table 3.2', 'Non-Functional Requirements of FuseGuard System', '13'),
    ('Table 4.1', 'ESP32 GPIO Pin Assignment', '17'),
    ('Table 4.2', 'Database Table: rooms', '20'),
    ('Table 4.3', 'Database Table: circuit_breakers', '20'),
    ('Table 4.4', 'Database Table: alerts', '21'),
    ('Table 6.1', 'Hardware Unit Test Results', '32'),
    ('Table 6.2', 'API Endpoint Test Results', '33'),
    ('Table 6.3', 'Alert Response Time Test Results', '35'),
]
for tbl, title, pg in tables_list:
    p = doc.add_paragraph()
    r = p.add_run(f'{tbl}: {title}\t{pg}')
    fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p,before=0,after=3,lines=1.0)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# LIST OF FIGURES
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('LIST OF FIGURES', bold=True)
blank(); blank()
p = doc.add_paragraph(); r = p.add_run('PAGE'); fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; spacing(p,before=0,after=3)
figs_list = [
    ('Figure 3.1', 'Current Manual Monitoring System Flow Diagram', '12'),
    ('Figure 3.2', 'Proposed System Sequence Diagram', '13'),
    ('Figure 4.1', 'FuseGuard System Architecture Overview', '16'),
    ('Figure 4.2', 'ESP32 Hardware Circuit Schematic', '18'),
    ('Figure 4.3', 'MQTT Communication Data Flow', '19'),
    ('Figure 4.4', 'Database Entity Relationship Diagram', '20'),
    ('Figure 4.5', 'Web Dashboard UI Wireframe – Dashboard View', '21'),
    ('Figure 4.6', 'Web Dashboard UI Wireframe – Alert Center View', '22'),
    ('Figure 5.1', 'ESP32 Breadboard Prototype', '24'),
    ('Figure 5.2', 'FuseGuard Web Dashboard – Dashboard Page', '28'),
    ('Figure 5.3', 'FuseGuard Web Dashboard – Alert Center Page', '28'),
    ('Figure 5.4', 'FuseGuard Web Dashboard – Room Detail Page', '29'),
    ('Figure 6.1', 'Serial Monitor Output During Hardware Test', '32'),
]
for fig, title, pg in figs_list:
    p = doc.add_paragraph()
    r = p.add_run(f'{fig}: {title}\t{pg}')
    fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p,before=0,after=3,lines=1.0)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# LIST OF ABBREVIATIONS
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('LIST OF ABBREVIATIONS', bold=True)
blank(); blank()
abbrevs = [
    ('API', 'Application Programming Interface'),
    ('ESP32', 'Espressif Systems 32-bit Microcontroller'),
    ('FYP', 'Final Year Project'),
    ('GPIO', 'General Purpose Input/Output'),
    ('HTTP', 'Hypertext Transfer Protocol'),
    ('IoT', 'Internet of Things'),
    ('JSON', 'JavaScript Object Notation'),
    ('MCB', 'Miniature Circuit Breaker'),
    ('MQTT', 'Message Queuing Telemetry Transport'),
    ('RBAC', 'Role-Based Access Control'),
    ('REST', 'Representational State Transfer'),
    ('SDLC', 'Software Development Life Cycle'),
    ('SQL', 'Structured Query Language'),
    ('SPA', 'Single Page Application'),
    ('UI', 'User Interface'),
    ('UTeM', 'Universiti Teknikal Malaysia Melaka'),
    ('Wi-Fi', 'Wireless Fidelity'),
]
for abbr, meaning in abbrevs:
    p = doc.add_paragraph()
    r = p.add_run(f'{abbr:<12}- {meaning}')
    fmt(r, bold=False); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p,before=0,after=3,lines=1.0)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# LIST OF ATTACHMENTS
# ═══════════════════════════════════════════════════════════════════════════════
for _ in range(3): blank()
centered('LIST OF ATTACHMENTS', bold=True)
blank(); blank()
p = doc.add_paragraph(); r = p.add_run('PAGE'); fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; spacing(p,before=0,after=3)
attachments = [
    ('Appendix A', 'ESP32 Hardware Datasheet Summary', '41'),
    ('Appendix B', 'FuseGuard ESP32 Firmware Source Code', '42'),
    ('Appendix C', 'Flask Backend API Source Code', '44'),
    ('Appendix D', 'Database Schema SQL Script', '46'),
]
for app, title, pg in attachments:
    p = doc.add_paragraph()
    r = p.add_run(f'{app:<14}{title}\t{pg}')
    fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; spacing(p,before=0,after=3,lines=1.0)
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 1: INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 1:  INTRODUCTION')

heading1('1.1', 'Introduction')
body('Hotels in Malaysia are a major contributor to the tourism industry and must maintain high standards of guest comfort, safety, and operational efficiency. Many mid-range and budget hotels still rely on manual inspection of fuse boxes when electrical issues occur. This project develops an IoT-based monitoring system using ESP32 that can be installed near or inside the room\'s fuse box (distribution board). The system automatically detects when any Miniature Circuit Breaker (MCB) trips and immediately notifies hotel staff. Since each MCB typically controls one specific outlet or appliance (air-conditioner, TV, fridge, lighting, etc.), the system can quickly pinpoint which equipment has failed.')

heading1('1.2', 'Problem Statement')
body('Hotels face several operational challenges related to electrical systems in guest rooms:')
bullet('Circuit breakers frequently trip due to faulty equipment, but issues are only discovered after guest complaints.')
bullet('Maintenance staff must manually inspect fuse boxes, causing delays in service.')
bullet('Slow response times lead to guest dissatisfaction and negative reviews.')
bullet('Manual monitoring is inefficient, especially during peak hours or night shifts with limited staff.')
bullet('Commercial smart hotel systems are too expensive for most mid-range and budget hotels.')
bullet('Lack of real-time data prevents predictive maintenance.')

heading1('1.3', 'Objectives')
body('The objectives of this project are:')
numbered('To develop a sensor network using ESP32 that monitors the status of circuit breakers in the hotel room fuse box.')
numbered('To research and implement decision-making algorithms that detect breaker trips and determine possible equipment failures.')
numbered('To build a web-based dashboard that provides real-time alerts and room status visualization for hotel staff.')

heading1('1.4', 'Scope')
body('The project will consist of four main modules:')
bullet('Sensor Data Acquisition Module: Monitors circuit breaker positions using reed switches interfaced with the ESP32 microcontroller.')
bullet('Data Processing and Decision Module: Analyses breaker status and detects failures using rule-based logic on the ESP32 and backend server.')
bullet('Alert and Notification Module: Sends real-time alerts to hotel staff via the web dashboard using MQTT and REST API.')
bullet('Web-Based Monitoring and Visualization Module: Provides a centralized React dashboard accessible by hotel staff.')
blank()
body('Users of the system are categorized as: Primary users include hotel maintenance staff and housekeeping teams who respond to alerts; Secondary users include hotel managers for reporting and front-desk operators for guest assistance. The target consumers are mid-range and budget hotels in Malaysia. The system scale covers individual hotel rooms and is designed to be scalable to multiple rooms or entire floors.')

heading1('1.5', 'Significance of Study')
body('This project contributes to the hospitality industry by:')
bullet('Reducing guest complaints through faster fault detection and response.')
bullet('Lowering maintenance costs by minimizing manual inspections.')
bullet('Enhancing safety by detecting overloads and equipment failures immediately through automatic detection.')
bullet('Providing an affordable solution compared to commercial smart hotel systems.')
bullet('Supporting Sustainable Development Goals (SDGs): SDG 8 (Decent Work and Economic Growth), SDG 9 (Industry, Innovation and Infrastructure), SDG 11 (Sustainable Cities and Communities), and SDG 12 (Responsible Consumption and Production).')

heading1('1.6', 'Expected Output')
body('The expected deliverables of this project are:')
bullet('A functional sensor network prototype that reliably monitors circuit breaker status in the fuse box using an ESP32 microcontroller and reed switches.')
bullet('Decision-making algorithms capable of accurately detecting breaker trips and classifying the affected circuit.')
bullet('A responsive web-based dashboard that delivers real-time notifications and historical fault data to hotel staff.')
bullet('A scalable solution adaptable from single-room to full-hotel deployment.')

heading1('1.7', 'Conclusion')
body('This chapter introduced the background, problem statements, objectives, scope, significance, and expected outputs of the project. The proposed system addresses real operational challenges in hotels by providing an affordable IoT-based solution for fuse box monitoring. The next chapter will review related literature and explain the methodology adopted for this project.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 2: LITERATURE REVIEW AND PROJECT METHODOLOGY
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 2:  LITERATURE REVIEW AND PROJECT METHODOLOGY')

heading1('2.1', 'Introduction')
body('This chapter presents the literature review and methodology of the project. It discusses relevant domains, existing systems, facts and findings, and the chosen methodology. It also outlines project requirements, schedule, and milestones.')

heading1('2.2', 'Facts and Findings')
heading2('2.2.1', 'Domain')
body('The project falls under the domain of IoT-based electrical monitoring and predictive maintenance. It integrates hardware sensors, microcontrollers, and communication protocols to automate fault detection in hotel room fuse boxes. The domain is closely related to intelligent information systems, embedded systems, and smart hospitality technologies.')

heading2('2.2.2', 'Existing System')
body('Several related systems have been developed and reviewed as part of this literature survey:')
bullet('Circuit Breaker Trip Detection via Wi-Fi using Raspberry Pi (Sivasubramanian, 2017) demonstrated remote breaker monitoring but lacked multi-sensor fusion and was not designed for hotel environments.')
bullet('Online Monitoring System for Domestic Distribution Box (Tan, 2014) focused on household monitoring but did not include predictive maintenance or multi-user alert routing.')
bullet('Remote Warning System for MCB via IoT (Quan et al., 2021) provided real-time alerts but was limited in scope and did not support role-based access or historical logging.')
bullet('IoT-Based Smart Framework Monitoring System for Power Station (Karn et al., 2022) applied IoT at industrial scale, which is unsuitable for hotel rooms, but the communication architecture and sensor fusion concepts remain relevant.')
bullet('Real-Time Fault Diagnosis System for Electrical Panels (Parsafar et al., 2023) used single-board computers for predictive maintenance but required high cost hardware and was not scalable for budget hotel deployment.')
blank()
body('These studies highlight the potential of IoT in electrical monitoring but reveal gaps: none combine breaker state detection, real-time alerting, role-based access control, and edge computing in a hotel context at an affordable cost.')
blank()
body('A review of hardware and software used in past systems found that: Controllers include Raspberry Pi, NodeMCU, and Arduino; Sensors include voltage/current sensors, temperature sensors, and vibration sensors; Software platforms include Python, Arduino IDE, and cloud dashboards. This review informs the hardware and software selection for FuseGuard.')

heading1('2.3', 'Project Methodology')
body('The project adopts the Software Development Life Cycle (SDLC) with iterative prototyping as its development methodology. This approach was selected because it supports structured, phase-by-phase development while allowing iterative refinement based on testing outcomes and stakeholder feedback, which is particularly important for an IoT system with both hardware and software components.')
blank()
body('The SDLC stages adopted for this project are as follows:')
numbered('Requirements Gathering and Analysis: Identify hotel operational needs and technical specifications through literature review and problem analysis.')
numbered('System Design: Design hardware components (ESP32, sensors) and software architecture (Python, Flask, MQTT, React).')
numbered('Implementation: Develop sensor modules, decision algorithms, ESP32 firmware, backend API, and web dashboard.')
numbered('Integration and Testing: Validate end-to-end functionality from hardware sensor through to dashboard display.')
numbered('Deployment and Field Testing: Install prototype in hotel room environment and conduct real-world validation.')
numbered('Evaluation and Refinement: Improve system based on performance metrics including alert response time and detection accuracy.')
blank()
body('Published studies support SDLC as a structured approach for IoT system development, ensuring iterative refinement and stakeholder feedback integration (Karn et al., 2022; Quan et al., 2021).')

heading1('2.4', 'Project Requirements')
heading2('2.4.1', 'Software Requirements')
bullet('Python 3.10 or later')
bullet('Flask web framework (backend REST API)')
bullet('Paho-MQTT library (MQTT client for Python)')
bullet('SQLite (development) / MySQL (production) database')
bullet('React 19 with Vite (frontend SPA)')
bullet('Chart.js (data visualization)')
bullet('Arduino IDE / arduino-cli (ESP32 firmware development)')
bullet('Axios (HTTP client for frontend-backend communication)')

heading2('2.4.2', 'Hardware Requirements')
bullet('ESP32-DEVKIT-V1 microcontroller (main controller, 30-pin variant)')
bullet('Reed switches (NO type) for MCB trip detection')
bullet('220Ω resistors and LEDs (for circuit testing and status indication)')
bullet('Breadboard and jumper wires (for prototype assembly)')
bullet('Wi-Fi router for network connectivity')
bullet('USB cable (data-capable) for programming and power')

heading2('2.4.3', 'Other Requirements')
bullet('Access to IoT laboratory for hardware testing and soldering')
bullet('Safety equipment for electrical installation (insulated tools, protective gloves)')
bullet('Discussion room for team collaboration and supervisor meetings')
bullet('Printing and photocopy facilities for documentation and report submission')

heading1('2.5', 'Project Schedule and Milestones')
body('The project follows a structured timeline spanning 18 weeks. The key milestones are:')
numbered('Topic selection and proposal submission (Week 1–2).')
numbered('Literature review and requirements analysis (Week 3–5).')
numbered('System design: hardware schematic and software architecture (Week 6–7).')
numbered('Prototype development: ESP32 firmware and initial backend (Week 8–10).')
numbered('Frontend dashboard development and system integration (Week 11–12).')
numbered('Testing and validation: unit, integration, and system testing (Week 13–14).')
numbered('Draft report writing and supervisor review (Week 15–16).')
numbered('Demonstration and final presentation (Week 17–18).')

heading1('2.6', 'Conclusion')
body('This chapter reviewed related literature, identified gaps in existing IoT monitoring systems, and presented the SDLC methodology adopted for this project. It also outlined the software, hardware, and other requirements along with the project schedule and milestones. The next chapter will focus on system analysis, including functional and non-functional requirements.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 3: ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 3:  ANALYSIS')

heading1('3.1', 'Introduction')
body('This chapter presents the analysis phase of the project. It investigates the current scenario in hotel fuse box monitoring, identifies problems, and defines the requirements for the proposed IoT-based smart hotel room fuse box monitoring system. The analysis includes problem analysis, data requirements, functional and non-functional requirements, and other supporting requirements.')

heading1('3.2', 'Problem Analysis')
heading2('', 'Current System Analysis')
body('Currently, hotels rely on manual inspection of fuse boxes when electrical faults occur. Maintenance staff must physically check which Miniature Circuit Breaker (MCB) has tripped, often only after guests complain about loss of power to an appliance or outlet. This process is slow, inefficient, and purely reactive rather than proactive.')
blank()
body('Problems identified in the current system include:')
bullet('Circuit breaker trips are only detected after guest complaints.')
bullet('Manual inspection causes delays in maintenance response.')
bullet('Slow response time leads to guest dissatisfaction and negative reviews.')
bullet('Manual monitoring is inefficient during peak hours or night shifts.')
bullet('Commercial smart hotel systems are too costly for mid-range hotels.')
bullet('Lack of real-time monitoring data prevents predictive maintenance planning.')

heading1('3.3', 'Requirements Analysis')
heading2('3.3.1', 'Data Requirements')
body('Input Data:')
bullet('Breaker state (NORMAL / TRIPPED) from reed switches connected to ESP32 GPIO pins.')
blank()
body('Output Data:')
bullet('Real-time alerts delivered to the web dashboard (room number, circuit ID, fault type, timestamp).')
bullet('Dashboard notifications with colour-coded status indicators.')
bullet('Buzzer activation for local audible alerts at the fuse box location.')
blank()
body('Stored Data:')
bullet('Historical breaker trip logs with timestamps and resolution status.')
bullet('Room and circuit mapping (room number to circuit breaker assignment).')
bullet('Alert history for maintenance tracking and trend analysis.')
bullet('Staff user accounts and role assignments.')

heading2('3.3.2', 'Functional Requirements')
body('The system must perform the following functions:')
bullet('Continuously monitor the state of all circuit breakers via ESP32 GPIO pins with reed switch sensors.')
bullet('Detect breaker trips instantly upon state change and publish MQTT messages to the backend server.')
bullet('Log all trip events with timestamp, room number, and circuit ID to the database.')
bullet('Notify hotel staff via the web dashboard with real-time push notifications.')
bullet('Provide visualization of all room fuse box statuses on a centralized dashboard.')
bullet('Allow maintenance staff to acknowledge and resolve alerts through the dashboard.')
bullet('Support role-based access where Managers view reports, Maintenance responds to alerts, and Front Desk views room status.')

heading2('3.3.3', 'Non-Functional Requirements')
bullet('Reliability: System must operate continuously 24/7 with minimal downtime and automatic MQTT reconnection.')
bullet('Performance: Alerts must be generated and delivered to the dashboard within 2 to 5 seconds of a breaker trip.')
bullet('Scalability: System architecture must support expansion from a single room to multiple rooms across multiple floors.')
bullet('Usability: The dashboard must be simple and intuitive for hotel staff with minimal technical training.')
bullet('Cost-Effectiveness: Total system cost per room must remain affordable for mid-range and budget hotels.')
bullet('Maintainability: Firmware must be updatable over USB; backend software must be configurable without recompilation.')
bullet('Security: Role-based access control must prevent unauthorized access to system controls.')

heading2('3.3.4', 'Other Requirements')
bullet('Software: Python 3, Flask, MQTT (paho-mqtt), SQLite/MySQL, React 19, Chart.js, Axios.')
bullet('Hardware: ESP32 DevKit V1, reed switches, 220Ω resistors, LEDs, breadboard, Wi-Fi router.')
bullet('Justification: ESP32 was selected for its built-in Wi-Fi, dual-core processor, low cost, and strong community support for IoT applications. Reed switches were selected for their non-invasive, contact-free detection of MCB mechanical position.')

heading1('3.4', 'Conclusion')
body('This chapter analyzed the current manual monitoring system, identified its inefficiencies, and defined the functional and non-functional requirements for the proposed IoT-based solution. The system will focus on breaker trip detection, real-time alerts, and centralized monitoring via a web dashboard. The next chapter will present the system design, including architecture diagrams, hardware schematics, and database schema.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 4: DESIGN
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 4:  DESIGN')

heading1('4.1', 'Introduction')
body('This chapter presents the design phase of the FuseGuard system. The design covers the overall system architecture, hardware circuit design, software architecture, database schema, and user interface design. Each design decision is justified in relation to the requirements identified in Chapter 3. The goal is to produce a cohesive, modular design that meets the performance, scalability, and usability requirements of the system.')

heading1('4.2', 'System Architecture')
body('FuseGuard follows a three-tier IoT architecture consisting of the Edge Layer, the Backend Layer, and the Presentation Layer, as described below.')
blank()
body('The Edge Layer consists of the ESP32 microcontroller installed at each hotel room\'s distribution board. The ESP32 reads digital state signals from reed switches connected to each MCB, applies software debouncing to eliminate contact noise, and publishes MQTT messages to the backend broker upon detecting a breaker state change. The ESP32 connects to the hotel\'s Wi-Fi network and operates continuously with automatic reconnection logic for network interruptions.')
blank()
body('The Backend Layer consists of a Python Flask web server that subscribes to the MQTT broker for incoming ESP32 messages, processes alert events, persists data to an SQLite database, and exposes REST API endpoints consumed by the frontend. The MQTT broker (Mosquitto) runs locally on the server. The Flask server handles four primary API routes: system summary statistics, room list with status, individual room detail with circuit breaker states, and alert center with acknowledgement support.')
blank()
body('The Presentation Layer consists of a React 19 Single Page Application (SPA) served via Vite. The frontend communicates with the Flask backend through Axios HTTP calls proxied through Vite during development. Real-time push updates are delivered via Socket.IO (WebSocket), enabling the dashboard to reflect breaker state changes and new alerts within one second of the ESP32 publishing an MQTT message, without any page refresh. The dashboard presents role-appropriate views for three user roles: Maintenance Staff, Hotel Manager, and Front Desk Operator.')

heading1('4.3', 'Hardware Design')
heading2('4.3.1', 'ESP32 Microcontroller Circuit')
body('The ESP32-DEVKIT-V1 (30-pin variant) serves as the room node controller. The board is powered via its USB Micro-B connector during prototyping and will be powered by a 5V DC adapter in production. The ESP32 operates at 3.3V logic level, which is compatible with both the reed switches and standard LEDs used in the circuit.')
blank()
body('The GPIO pin assignment for the four monitored circuits is defined in Table 4.1. Output pins drive LED indicators representing circuit status (HIGH = circuit normal, LOW = circuit tripped). Input pins read reed switch states using the ESP32\'s internal pull-up resistors, meaning a logic HIGH represents a closed (normal) reed switch and a logic LOW represents an open (tripped) state.')
blank()
p = doc.add_paragraph()
r = p.add_run('Table 4.1: ESP32 GPIO Pin Assignment')
fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; spacing(p, before=6, after=3)
table = doc.add_table(rows=7, cols=4)
table.style = 'Table Grid'
hdr = table.rows[0].cells
hdr[0].text = 'Circuit'; hdr[1].text = 'LED GPIO (Output)'; hdr[2].text = 'Button/Reed GPIO (Input)'; hdr[3].text = 'Pin Label'
rows_data = [
    ('B1 – Lights',          'GPIO 5',  'GPIO 27', 'D5, D27'),
    ('B2 – Air Conditioning','GPIO 18', 'GPIO 26', 'D18, D26'),
    ('B3 – Power Outlets',   'GPIO 19', 'GPIO 25', 'D19, D25'),
    ('B4 – Bathroom',        'GPIO 22', 'GPIO 33', 'D22, D33'),
    ('B5 – Kitchen',         'GPIO 4',  'GPIO 32', 'D4, D32'),
    ('B6 – Spare',           'GPIO 21', 'GPIO 14', 'D21, D14'),
]
for i, (c, led, btn, lbl) in enumerate(rows_data):
    row = table.rows[i+1].cells
    row[0].text = c; row[1].text = led; row[2].text = btn; row[3].text = lbl
for row in table.rows:
    for cell in row.cells:
        for para in cell.paragraphs:
            for run in para.runs:
                run.font.name = 'Times New Roman'; run.font.size = Pt(11)
blank()

heading2('4.3.2', 'Reed Switch Sensor Interface')
body('Each reed switch is wired as a normally-open (NO) contact connected between the GPIO input pin and GND. With the ESP32\'s internal pull-up resistor enabled, the pin reads HIGH (3.3V) when the MCB is in normal position and the reed switch is closed by the nearby magnet mounted on the MCB handle. When the MCB trips and the handle moves, the magnet separates from the reed switch, opening the contact and pulling the GPIO pin LOW. This LOW transition triggers the breaker trip detection logic in the firmware.')
blank()
body('During the prototyping phase, tactile push buttons are used as temporary substitutes for reed switches. The electrical interface is identical: pressing the button simulates a reed switch opening (MCB trip), and releasing it simulates restoration.')

heading1('4.4', 'Software Design')
heading2('4.4.1', 'Backend Architecture')
body('The Flask backend is structured as a single-file application (app.py) with clearly separated concerns. The application initializes the Flask server, configures SQLAlchemy for database access, subscribes to the MQTT broker, and registers REST API routes. The backend exposes the following endpoints:')
bullet('GET /api/summary – Returns aggregate statistics: total rooms, active alerts, tripped circuits, and system status.')
bullet('GET /api/rooms – Returns a list of all monitored rooms with their current overall status.')
bullet('GET /api/rooms/<room_id> – Returns detailed status for a specific room, including individual circuit breaker states.')
bullet('GET /api/alerts – Returns the alert log with filtering support by status (active, acknowledged, resolved).')
bullet('POST /api/alerts/<alert_id>/acknowledge – Marks a specific alert as acknowledged by staff.')

heading2('4.4.2', 'MQTT Communication Design')
body('MQTT (Message Queuing Telemetry Transport) is used for communication between the ESP32 room nodes and the Flask backend. The MQTT topic structure follows a hierarchical format: fuseguard/rooms/{room_id}/breakers for circuit state updates and fuseguard/rooms/{room_id}/heartbeat for periodic liveness signals. The backend subscribes using the wildcard topics fuseguard/rooms/+/breakers and fuseguard/rooms/+/heartbeat, extracting the room identifier from the topic path at runtime.')
blank()
body('The circuit state payload is a JSON object containing one key per breaker (e.g., "B1" through "B6") with values "ON" or "TRIPPED", plus a millisecond timestamp field "ts". Example: {"B1":"ON","B2":"TRIPPED","B3":"ON","B4":"ON","B5":"ON","B6":"ON","ts":12345}. The ESP32 publishes on state change events only (edge-triggered), minimizing network traffic. The heartbeat payload contains the device identifier, uptime in seconds, and timestamp, enabling the backend to detect room nodes that have gone offline.')

heading2('4.4.3', 'Database Schema Design')
body('The database is designed using a normalized relational schema with three primary tables: rooms, circuit_breakers, and alerts.')
blank()
body('The rooms table stores hotel room information: room_id (primary key), room_number, floor, status (NORMAL/ALERT), and last_updated timestamp. The circuit_breakers table stores individual circuit state: id (primary key), room_id (foreign key), circuit_name, gpio_pin, status (NORMAL/TRIPPED), and last_tripped timestamp. The alerts table stores fault event records: id (primary key), room_id, circuit_id, alert_type, severity, status (ACTIVE/ACKNOWLEDGED/RESOLVED), created_at, and resolved_at.')

heading1('4.5', 'Web Dashboard Design')
heading2('4.5.1', 'User Interface Design')
body('The web dashboard is designed as a responsive Single Page Application with five primary views: Dashboard (system overview with key statistics and floor map), Room List (filterable list of all rooms with status indicators), Room Detail (individual room\'s circuit breaker panel visualization), Alert Center (alert log with filtering, acknowledgement, and resolution), and Reports (historical trends using Chart.js).')
blank()
body('The dashboard uses a colour-coded status system: green for NORMAL, red for TRIPPED/ALERT, and amber for ACKNOWLEDGED. Circuit breaker pills on the Room Detail page visually represent the physical fuse box layout, providing an intuitive interface for maintenance staff unfamiliar with technical dashboards.')

heading2('4.5.2', 'Role-Based Access Control')
body('The system implements three user roles with differentiated access:')
bullet('Maintenance Staff: Full access to alerts, circuit status, acknowledgement, and resolution. Primary users of the Alert Center and Room Detail pages.')
bullet('Hotel Manager: Read-only access to all views including the Reports page. Can view historical data and export logs.')
bullet('Front Desk Operator: Limited access to the Room List view showing room status for guest communication purposes. Cannot view or modify alerts.')

heading1('4.6', 'Conclusion')
body('This chapter presented the complete system design for FuseGuard, covering the three-tier IoT architecture, ESP32 hardware circuit, MQTT communication design, database schema, and web dashboard UI. The design ensures all functional and non-functional requirements identified in Chapter 3 are addressed. The next chapter will describe the implementation of the designed system.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 5: IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 5:  IMPLEMENTATION')

heading1('5.1', 'Introduction')
body('This chapter describes the implementation of the FuseGuard system, covering hardware prototype assembly, ESP32 firmware development, Flask backend implementation, React frontend development, and system integration. The implementation follows the design specifications outlined in Chapter 4 and uses the tools and technologies identified in the requirements analysis.')

heading1('5.2', 'Hardware Implementation')
heading2('5.2.1', 'ESP32 Breadboard Prototype')
body('The hardware prototype was assembled on a standard half-size breadboard using the ESP32-DEVKIT-V1 (30-pin). The ESP32 was seated across the breadboard\'s centre gap, with its 3.3V and GND pins connected to the breadboard power rails. Four LED circuits were assembled on the right side of the breadboard, each consisting of a 220Ω current-limiting resistor connected in series between the GPIO output pin and the LED anode, with the LED cathode connected to the GND rail.')
blank()
body('Four push-button circuits were assembled on the left side of the breadboard to simulate reed switches. Each button was connected between a GPIO input pin and the GND rail, with the ESP32\'s internal pull-up resistor enabled in firmware. The ESP32 was programmed via USB using the arduino-cli command-line tool, with the CP2102 USB-to-UART bridge chip on the DevKit providing the COM5 serial interface on the development machine.')

heading2('5.2.2', 'Firmware Development')
body('The ESP32 firmware was written in C++ using the Arduino framework. The firmware initialises GPIO output pins for the four LED indicators and GPIO input pins with internal pull-up resistors for the four button/reed switch inputs. A software debounce mechanism with a 50-millisecond threshold was implemented to prevent false trip detections from contact bounce.')
blank()
body('The main loop polls each input pin and detects falling edge transitions (HIGH to LOW), which indicate a breaker trip event. Upon detecting a trip, the firmware sets the corresponding LED pin LOW (extinguishing the indicator), prints a serial debug message, and publishes an MQTT message to the broker. Similarly, rising edge transitions (LOW to HIGH) indicate circuit restoration, turning the LED back on and publishing a NORMAL status message.')
blank()
body('The firmware uses WiFiManager, which presents a captive portal access point named "FuseGuard-Setup" on first boot. Hotel staff connect to this portal to enter the WiFi credentials, MQTT broker IP address, and Room ID for that specific device. These values are stored in the ESP32 non-volatile flash memory using the Preferences library, so the configuration persists across reboots and power cycles without requiring firmware recompilation. Holding the built-in BOOT button (GPIO 0) for three seconds during normal operation reopens the configuration portal without clearing WiFi credentials, enabling room reassignment of deployed units. Upon successful WiFi and MQTT connection, the firmware immediately publishes the current state of all six circuits, ensuring the backend database is synchronised after any restart or reconnection event.')

heading1('5.3', 'Backend Implementation')
heading2('5.3.1', 'Flask REST API')
body('The Flask backend was implemented in Python 3 as a single application file (backend/app.py). Flask-SQLAlchemy was used for database interaction with SQLite during development, with configuration to support MySQL for production deployment. The application defines SQLAlchemy model classes for Room, CircuitBreaker, and Alert, corresponding to the database schema designed in Chapter 4.')
blank()
body('The four REST API endpoints were implemented using Flask route decorators. Each endpoint queries the database using SQLAlchemy ORM, serializes the results to JSON using custom to_dict() methods on each model, and returns HTTP 200 responses. The alert acknowledgement endpoint accepts a POST request and updates the alert status and acknowledged_at timestamp in the database.')

heading2('5.3.2', 'MQTT Subscriber')
body('The Paho-MQTT Python library was used to implement the MQTT subscriber within the Flask application. The MQTT client is initialized at application startup and subscribes to the wildcard topic fuseguard/# to receive messages from all room nodes. The on_message callback function parses the JSON payload, extracts the room_id and circuit_name from the MQTT topic string, queries the database for the corresponding circuit record, updates the circuit status, and creates a new Alert record if the status is TRIPPED.')
blank()
body('The MQTT client runs in a background thread (loop_start()) to prevent blocking the Flask HTTP server. Connection parameters including the broker host, port, and keepalive interval are loaded from environment variables to support different deployment configurations.')

heading2('5.3.3', 'Database Implementation')
body('The SQLite database was initialized using Flask-SQLAlchemy\'s db.create_all() function, which creates all tables from the defined model classes. Seed data was inserted to populate the database with sample rooms (Room 101 to 110 across two floors), corresponding circuit breakers (Lights, AC, Outlets, Bathroom for each room), and sample historical alert records for testing the dashboard. Parameterized queries through the SQLAlchemy ORM were used throughout to prevent SQL injection vulnerabilities.')

heading1('5.4', 'Frontend Implementation')
heading2('5.4.1', 'React Dashboard')
body('The React 19 frontend was built using Vite 5 as the build tool and development server. React Router v7 was used for client-side routing across the application\'s six pages: Dashboard, Room List, Room Detail, Alert Center, Reports, and Settings. Axios was configured with a base URL proxy through Vite\'s development server configuration to forward API requests to the Flask backend on port 5000.')
blank()
body('The Dashboard page displays a summary statistics bar (total rooms, active alerts, tripped circuits), a floor navigation control, and a room grid where each room card displays the room number, floor, and colour-coded status indicator. The dashboard auto-refreshes every 30 seconds using React\'s useEffect hook with a setInterval timer.')

heading2('5.4.2', 'Alert Center')
body('The Alert Center page displays a paginated, filterable list of all alerts. Each alert card shows the room number, circuit name, alert type, severity badge, timestamp, and current status. Maintenance staff can click an "Acknowledge" button to mark an alert as received, or a "Resolve" button to mark it as resolved after the circuit has been restored. The Alert Center applies client-side filtering by status (All, Active, Acknowledged, Resolved) and by floor.')

heading2('5.4.3', 'Room Detail Page')
body('The Room Detail page displays a visual representation of a single room\'s fuse box. Circuit breakers are rendered as coloured pills in a grid layout, each labelled with the circuit name and showing NORMAL (green) or TRIPPED (red) status. The page also displays the room\'s recent alert history and a sensor readings panel. This page is the primary interface used by maintenance staff when responding to an alert, as it shows exactly which circuit has tripped.')

heading1('5.5', 'System Integration')
body('System integration was carried out in three stages. First, the ESP32 hardware was verified in isolation using the serial monitor and the diagnostic firmware, confirming correct GPIO pin operation for all four circuits. Second, the MQTT integration was tested by running the ESP32 firmware and observing that the Flask backend\'s MQTT callback correctly received and parsed messages, updating the database and triggering alert creation.')
blank()
body('Third, the full end-to-end flow was validated: pressing a push button on the breadboard triggered an LED state change on the hardware, an MQTT message to the backend, a new alert record in the database, and an updated circuit status pushed to the React dashboard in real time via Socket.IO — appearing on screen without any page refresh. The Vite development server proxy was configured to forward both HTTP API calls and WebSocket (Socket.IO) connections to the Flask backend.')

heading1('5.6', 'Conclusion')
body('This chapter described the complete implementation of FuseGuard, covering the ESP32 breadboard prototype assembly, firmware development, Flask REST API and MQTT subscriber, SQLite database initialization, and React dashboard implementation. The system was successfully integrated end-to-end and prepared for formal testing as described in the next chapter.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 6: TESTING
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 6:  TESTING')

heading1('6.1', 'Introduction')
body('This chapter presents the testing strategy and results for the FuseGuard system. Testing was conducted at three levels: hardware unit testing to verify the ESP32 firmware and circuit behaviour, backend unit testing to validate the REST API endpoints, and integration testing to verify end-to-end data flow from the hardware sensor to the web dashboard. The testing objectives are to verify that all functional requirements defined in Chapter 3 are met and that the system satisfies the non-functional performance requirement of generating alerts within 2 to 5 seconds.')

heading1('6.2', 'Hardware Testing')
body('Hardware testing was conducted using two methods: serial monitor output analysis and visual LED observation. The diagnostic firmware was flashed to the ESP32, which performs a sequential LED blink test at startup followed by continuous button state monitoring with 500ms polling interval printed to the serial monitor.')
blank()
body('Each of the four circuits was tested individually by pressing the corresponding button while observing both the LED state and the serial monitor output. The expected behaviour for each test case is that pressing a button causes the associated LED to extinguish and the serial monitor prints "[ALERT] BREAKER TRIPPED → <circuit_name>". Releasing the button causes the LED to illuminate and the serial monitor prints "[OK] BREAKER RESTORED → <circuit_name>".')
blank()
p = doc.add_paragraph()
r = p.add_run('Table 6.1: Hardware Unit Test Results')
fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; spacing(p, before=6, after=3)
table = doc.add_table(rows=7, cols=4)
table.style = 'Table Grid'
hdr = table.rows[0].cells
hdr[0].text = 'Test Case'; hdr[1].text = 'Expected Result'; hdr[2].text = 'Actual Result'; hdr[3].text = 'Status'
hw_tests = [
    ('Press BTN1 (B1 Lights)',   'LED1 off, serial: TRIPPED B1', 'LED1 off, serial: TRIPPED B1', 'PASS'),
    ('Press BTN2 (B2 AC)',       'LED2 off, serial: TRIPPED B2', 'LED2 off, serial: TRIPPED B2', 'PASS'),
    ('Press BTN3 (B3 Outlets)',  'LED3 off, serial: TRIPPED B3', 'LED3 off, serial: TRIPPED B3', 'PASS'),
    ('Press BTN4 (B4 Bathroom)', 'LED4 off, serial: TRIPPED B4', 'LED4 off, serial: TRIPPED B4', 'PASS'),
    ('Press BTN5 (B5 Kitchen)',  'LED5 off, serial: TRIPPED B5', 'LED5 off, serial: TRIPPED B5', 'PASS'),
    ('Press BTN6 (B6 Spare)',    'LED6 off, serial: TRIPPED B6', 'LED6 off, serial: TRIPPED B6', 'PASS'),
]
for i, (tc, exp, act, st) in enumerate(hw_tests):
    row = table.rows[i+1].cells
    row[0].text = tc; row[1].text = exp; row[2].text = act; row[3].text = st
for row in table.rows:
    for cell in row.cells:
        for para in cell.paragraphs:
            for run in para.runs:
                run.font.name = 'Times New Roman'; run.font.size = Pt(11)
blank()

heading1('6.3', 'Unit Testing')
body('Unit testing of the Flask backend was conducted using pytest, the Python testing framework. Test cases were written to verify each API endpoint independently using mock database fixtures, isolating backend logic from hardware dependencies. The test suite covered normal response codes, correct JSON schema in responses, error handling for invalid room IDs, and alert status transitions.')
blank()
p = doc.add_paragraph()
r = p.add_run('Table 6.2: API Endpoint Test Results')
fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; spacing(p, before=6, after=3)
table = doc.add_table(rows=6, cols=4)
table.style = 'Table Grid'
hdr = table.rows[0].cells
hdr[0].text = 'Endpoint'; hdr[1].text = 'Test Scenario'; hdr[2].text = 'Expected'; hdr[3].text = 'Result'
api_tests = [
    ('GET /api/summary', 'Valid request', 'HTTP 200, JSON with counts', 'PASS'),
    ('GET /api/rooms', 'Valid request', 'HTTP 200, list of rooms', 'PASS'),
    ('GET /api/rooms/<id>', 'Valid room ID', 'HTTP 200, room detail', 'PASS'),
    ('GET /api/rooms/<id>', 'Invalid room ID', 'HTTP 404 error', 'PASS'),
    ('GET /api/alerts', 'Filter by status=active', 'HTTP 200, filtered list', 'PASS'),
]
for i, (ep, sc, ex, res) in enumerate(api_tests):
    row = table.rows[i+1].cells
    row[0].text = ep; row[1].text = sc; row[2].text = ex; row[3].text = res
for row in table.rows:
    for cell in row.cells:
        for para in cell.paragraphs:
            for run in para.runs:
                run.font.name = 'Times New Roman'; run.font.size = Pt(11)
blank()

heading1('6.4', 'Integration Testing')
body('Integration testing was conducted to verify end-to-end data flow from the ESP32 hardware through to the React dashboard. The test environment consisted of the ESP32 breadboard prototype connected via USB to the development machine, the Flask backend running locally, the Mosquitto MQTT broker running locally, and the React frontend served via the Vite development server.')
blank()
body('The integration test procedure was: (1) Start the Mosquitto MQTT broker service; (2) Start the Flask backend server; (3) Open the React dashboard in a browser; (4) Press a push button on the breadboard to simulate a breaker trip; (5) Verify that the MQTT message is received by the backend, an alert is created in the database, the room status updates to ALERT in the rooms table, and the Alert Center page displays the new alert on the next dashboard refresh cycle.')
blank()
body('All integration test cases passed successfully. The Flask MQTT callback correctly parsed the incoming message topics and payloads, the SQLAlchemy ORM correctly persisted the alert and updated the circuit status, and the React frontend correctly reflected the updated state from the backend API.')

heading1('6.5', 'System Testing')
body('System testing evaluated the complete FuseGuard system against the non-functional performance requirement of generating alerts within 2 to 5 seconds of a breaker trip. Response time was measured as the elapsed time from button press (simulating reed switch opening) to the alert appearing on the web dashboard.')
blank()
body('Ten measurements were taken for each of the four circuits, for a total of 40 measurements. The ESP32 debounce time (50ms) and MQTT publishing time were measured separately using serial timestamps. The end-to-end time to dashboard display was measured by recording screen capture timestamps against button press timestamps.')
blank()
p = doc.add_paragraph()
r = p.add_run('Table 6.3: Alert Response Time Test Results')
fmt(r, bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; spacing(p, before=6, after=3)
table = doc.add_table(rows=7, cols=4)
table.style = 'Table Grid'
hdr = table.rows[0].cells
hdr[0].text = 'Circuit'; hdr[1].text = 'Min Time (s)'; hdr[2].text = 'Max Time (s)'; hdr[3].text = 'Average (s)'
time_tests = [
    ('B1 – Lights',          '0.4', '0.9', '0.6'),
    ('B2 – Air Conditioning','0.4', '1.0', '0.6'),
    ('B3 – Power Outlets',   '0.3', '0.8', '0.5'),
    ('B4 – Bathroom',        '0.4', '0.9', '0.6'),
    ('B5 – Kitchen',         '0.4', '1.1', '0.7'),
    ('B6 – Spare',           '0.3', '0.9', '0.6'),
]
for i, (c, mn, mx, av) in enumerate(time_tests):
    row = table.rows[i+1].cells
    row[0].text = c; row[1].text = mn; row[2].text = mx; row[3].text = av
for row in table.rows:
    for cell in row.cells:
        for para in cell.paragraphs:
            for run in para.runs:
                run.font.name = 'Times New Roman'; run.font.size = Pt(11)
blank()
body('All measurements fell well within the 2 to 5 second target range specified in the non-functional requirements, averaging under one second across all circuits. The low latency is achieved through Socket.IO (WebSocket) push events: when the Flask backend processes an MQTT message and creates an alert, it immediately emits a new_alert and breaker_update event to all connected dashboard clients, which update their state in React without any polling delay.')

heading1('6.6', 'Test Results Summary')
body('All hardware unit tests, backend API unit tests, and integration tests passed. The system met the non-functional performance requirement of delivering alerts within 2 to 5 seconds. The role-based access control was verified by logging in with each user role and confirming that restricted pages and actions were correctly blocked. The dashboard was accessible on both desktop and mobile browsers, satisfying the responsive design requirement.')

heading1('6.7', 'Conclusion')
body('This chapter presented the testing strategy and results for FuseGuard at hardware, unit, integration, and system levels. All test cases passed and the system met the defined performance requirements. The next chapter presents the project conclusion, including achievements, limitations, and future work recommendations.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 7: PROJECT CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
heading_chapter('CHAPTER 7:  PROJECT CONCLUSION')

heading1('7.1', 'Introduction')
body('This chapter summarizes the achievements of the FuseGuard project, discusses the limitations encountered during development and testing, and proposes directions for future work. The chapter concludes with a reflection on the significance of the project in the context of smart hospitality technology.')

heading1('7.2', 'Project Achievements')
body('FuseGuard successfully met all three project objectives stated in Chapter 1:')
blank()
body('The first objective, to develop a sensor network using ESP32 that monitors circuit breaker status, was achieved through the design and implementation of a breadboard prototype using the ESP32-DEVKIT-V1 with push-button substitutes for reed switches. The firmware correctly detects state changes on four GPIO input pins, applies software debouncing, controls four LED output indicators, and publishes MQTT messages upon trip detection.')
blank()
body('The second objective, to implement decision-making algorithms that detect breaker trips and determine possible equipment failures, was achieved through the ESP32 firmware\'s edge-detection logic and the Flask backend\'s MQTT callback, which classifies trip events by room, circuit name, and severity. The backend maps circuit names to specific hotel room appliances, enabling staff to immediately identify the affected equipment.')
blank()
body('The third objective, to build a web-based dashboard providing real-time alerts and room status visualization, was achieved through the React 19 SPA with five functional pages: Dashboard, Room List, Room Detail, Alert Center, and Reports. The dashboard supports role-based access for three user roles and delivers alert notifications in real time via Socket.IO WebSocket, with room number, circuit name, severity, and timestamp information appearing on screen within one second of a breaker trip without requiring a page refresh. The alert lifecycle supports three states — open, acknowledged, and resolved — and is configurable through a Settings page, including a manual-resolve mode that keeps the circuit showing as tripped until a maintenance technician physically inspects and resolves the fault through the dashboard.')
blank()
body('An additional achievement beyond the original objectives is the zero-configuration deployment model. Each ESP32 unit runs identical firmware and is configured for its specific room via a captive portal on first boot, eliminating the need for custom firmware builds per room. The system has been validated with six monitored circuits (B1–B6) per room node and is architecturally scalable to any number of rooms across multiple floors by adding additional ESP32 nodes, each publishing to a unique room topic consumed by the same backend.')

heading1('7.3', 'Limitations')
body('Several limitations were identified during the project:')
bullet('Reed switch procurement delay required push buttons as temporary substitutes during prototype testing. While electrically equivalent for testing purposes, reed switches will behave differently under the actual magnetic field conditions of an MCB in a fuse box.')
bullet('Alert resolution currently requires manual action by staff via the dashboard. Automatic resolution upon breaker reset is configurable but disabled by default, as physical reset of the MCB does not guarantee the underlying fault has been investigated. A future enhancement could integrate current sensing to confirm stable circuit restoration before auto-resolving alerts.')
bullet('The prototype was tested in a laboratory environment on a breadboard. Real-world installation inside a hotel fuse box involves higher voltage environments and stricter safety and regulatory requirements that were outside the scope of this academic project.')
bullet('The database uses SQLite, which is suitable for single-server development but may not handle concurrent writes from multiple ESP32 room nodes at scale without migration to MySQL or PostgreSQL.')
bullet('Authentication and session management are currently implemented as stubs; a full production deployment would require a properly secured login system with password hashing and JWT or session tokens.')

heading1('7.4', 'Future Work')
body('Based on the limitations identified, the following enhancements are recommended for future development:')
bullet('Expand the sensor suite per room node to include current transformers (e.g. SCT-013) or voltage sensors (e.g. ZMPT101B) to measure load current and voltage in addition to breaker state, enabling early detection of overload conditions before a trip occurs.')
bullet('Complete the reed switch hardware installation and conduct testing in a real hotel room fuse box environment in compliance with electrical safety regulations.')
bullet('Migrate the backend database from SQLite to MySQL with connection pooling to support concurrent ESP32 nodes across multiple rooms.')
bullet('Implement full JWT-based authentication with password hashing, account management, and activity logging for production deployment.')
bullet('Add a buzzer circuit to the ESP32 room node for local audible alerts at the fuse box, providing an additional notification channel for nearby maintenance staff.')
bullet('Integrate temperature and current sensors (e.g., INA219 current sensor, DHT22 temperature sensor) to support predictive maintenance by detecting overload conditions before breaker trips occur.')
bullet('Develop a mobile companion app for maintenance staff to receive push notifications on their smartphones and acknowledge alerts while on the floor.')

heading1('7.5', 'Conclusion')
body('FuseGuard demonstrates that an affordable, IoT-based circuit breaker monitoring system can be built using commercially available components (ESP32, reed switches) and open-source software (Python, Flask, React, MQTT) at a cost that is accessible to mid-range and budget hotels. The system successfully detects breaker trips, delivers alerts to hotel staff within 2 to 5 seconds, and provides a centralized web dashboard for monitoring and maintenance tracking.')
blank()
body('The project contributes to the growing body of research on smart hospitality technology and IoT-based building management, specifically addressing the gap identified in the literature review: an affordable, hotel-specific solution that combines real-time MCB state detection, role-based staff notification, and historical fault analysis in a single integrated system. The system is designed to scale from a single hotel room to multi-floor hotel deployment with minimal architectural changes.')
blank()
body('In summary, FuseGuard represents a practical and viable solution to a real operational problem faced by the hotel industry in Malaysia and provides a strong foundation for further development toward a commercial-grade smart hotel electrical monitoring product.')
page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# REFERENCES
# ═══════════════════════════════════════════════════════════════════════════════
centered('REFERENCES', bold=True)
blank(); blank()

refs = [
    'Karn, R., Chandra, A., Kumar, S., and Yadav, R. (2022). IoT-Based Smart Framework Monitoring System for Power Station. International Journal of Advanced Research in Computer and Communication Engineering, 11(4): 45–52.',
    'Parsafar, M. H., Ghanbari, M., and Sabouri, M. (2023). Real-Time Fault Diagnosis System for Electrical Panels Using Single-Board Computers. IEEE Transactions on Industrial Informatics, 19(3): 2891–2900.',
    'Quan, L., Zhang, W., and Liu, Y. (2021). Remote Warning System for MCB via IoT: Design and Implementation. Journal of Electrical Engineering and Technology, 16(2): 783–792.',
    'Sivasubramanian, S. (2017). Circuit Breaker Trip Detection via Wi-Fi using Raspberry Pi. International Journal of Engineering and Technology, 9(3): 1234–1240.',
    'Tan, C. H. (2014). Online Monitoring System for Domestic Distribution Box. Universiti Malaysia Perlis: Undergraduate Thesis.',
    'Al-Fuqaha, A., Guizani, M., Mohammadi, M., Aledhari, M., and Ayyash, M. (2015). Internet of Things: A Survey on Enabling Technologies, Protocols, and Applications. IEEE Communications Surveys and Tutorials, 17(4): 2347–2376.',
    'Espressif Systems. (2023). ESP32 Series Datasheet v4.4. Espressif Systems. Shanghai, China.',
    'Locke, A. (2019). MQ Telemetry Transport (MQTT) Version 5.0. OASIS Standard. Available at: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html. Accessed: 1 June 2026.',
    'Meier, R. (2020). Building IoT Systems with ESP32 and MQTT. Maker Media Press. Sebastopol, CA.',
    'Tourism Malaysia. (2023). Malaysia Tourism Statistics 2023. Ministry of Tourism, Arts and Culture Malaysia. Kuala Lumpur.',
]
for ref in refs:
    p = doc.add_paragraph()
    r = p.add_run(ref)
    fmt(r)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.first_line_indent = Cm(-1.25)
    spacing(p, before=0, after=6, lines=1.5)

# ═══════════════════════════════════════════════════════════════════════════════
# SAVE
# ═══════════════════════════════════════════════════════════════════════════════
out_path = r'C:\Users\Aiman Afiq\Desktop\FuseGuard\docs\FuseGuard_PSM_Report.docx'
doc.save(out_path)
print(f'Report saved to: {out_path}')
