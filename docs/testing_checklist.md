# FuseGuard — Full Functionality Testing Checklist

Complete these checks top-to-bottom. Each item assumes the previous one passed.

---

## PART 1 — Environment Setup

### 1.1 Run the automated tests first
```powershell
# From the project root, inside the backend venv
cd backend
pip install pytest        # if not already installed
python -m pytest ../tests -v
```
**Expected:** All tests pass. If any fail, fix before continuing manual testing.

---

### 1.2 Seed the database
```powershell
cd backend
python seed.py
```
**Expected output:**
```
Cleared existing data.
Seed complete — 24 rooms, 144 breakers, 3 open alerts.
Admin login  email: muhdaimanafiq@gmail.com  password: admin123
```

---

### 1.3 Start the backend
```powershell
cd backend
python app.py
```
**Expected:** Server starts on port 5000, no errors. If MQTT is configured, you should see:
```
MQTT listener thread started (broker=...)
Alert repeater thread started
```

---

### 1.4 Start the frontend
Open a second terminal:
```powershell
cd frontend
npm run dev
```
**Expected:** Vite server starts, URL shown (usually `http://localhost:5173`)

---

## PART 2 — Login Page

Open `http://localhost:5173` in a browser.

| # | Action | Expected Result |
|---|--------|----------------|
| 2.1 | Page loads | Login form appears — FuseGuard branding, Email + Password fields, Sign In button |
| 2.2 | Type anything in Password, click **Show** | Password text becomes visible; button label changes to **Hide** |
| 2.3 | Click **Hide** | Password is masked again |
| 2.4 | Submit empty form | Browser validation — required fields highlighted |
| 2.5 | Enter wrong password, click **Sign In** | Button shows spinner + "Signing in…"; then red error message "Invalid email or password" |
| 2.6 | Enter correct credentials (`muhdaimanafiq@gmail.com` / `admin123`), click **Sign In** | Spinner shows briefly, then redirects to Dashboard |

---

## PART 3 — Dashboard

| # | Action | Expected Result |
|---|--------|----------------|
| 3.1 | Dashboard loads | Four stat tiles visible: Total Rooms (24), Active Alerts (3), Normal Status (21), Tripped Breakers |
| 3.2 | Look at the floor visual section | Three rooms should appear as tripped tiles: 102 (B1), 305 (B2), 402 (B1) |
| 3.3 | Click on a tripped room tile (e.g. 102) | Navigates to Room Detail for Room 102 |
| 3.4 | Press browser Back | Returns to Dashboard |
| 3.5 | Look at Recent Alerts list | 3 open alerts listed with room, breaker, severity |
| 3.6 | Look at the header | Alert badge (red circle) shows **3** on the Alerts button |

---

## PART 4 — Room List

Click **Room List** in the sidebar.

| # | Action | Expected Result |
|---|--------|----------------|
| 4.1 | Page loads | 24 rooms listed, sorted by floor then room number |
| 4.2 | Rooms 102, 305, 402 | Show a red dot indicator and a red pill for the tripped circuit (pill shows circuit name e.g. "Lights" or label e.g. "B1") |
| 4.3 | All other rooms | Show a green dot indicator with green circuit pills |
| 4.4 | Open **Floor** dropdown → select Floor 1 | Only 6 rooms shown (101–106) |
| 4.5 | Open **Floor** dropdown → select Floor 3 | Only 6 rooms shown (301–306) |
| 4.6 | Clear the floor filter | All 24 rooms return |
| 4.7 | Type `102` in the search box | Only Room 102 shown |
| 4.8 | Click the **×** next to the search | Search clears, all rooms return |
| 4.9 | Type `5` in search | Shows rooms containing "5" (105, 205, 305, 405, etc.) |
| 4.10 | Click any room row | Navigates to that room's detail page |

---

## PART 5 — Room Detail

Navigate to Room 102 (which has a tripped breaker).

| # | Action | Expected Result |
|---|--------|----------------|
| 5.1 | Page loads | Header shows "Room 102", Floor 1 |
| 5.2 | Breaker Panel | B1 shows as red card with glowing red dot ("Tripped"); B2, B3 show green |
| 5.3 | Room Status sidebar | Status shows "Tripped" in red; Open Alerts = 1 |
| 5.4 | Open Alerts sidebar | Shows the B1 alert with timestamp |
| 5.5 | Alert History table | Shows the B1 alert with ID, severity, status, time |
| 5.6 | **Resolve All (1)** button | Appears active (red-tinted). Click it → "1 alert(s) resolved." message |
| 5.7 | After resolving | Open Alerts sidebar disappears; Resolve All button greys out |
| 5.8 | Alert History | Previous alert now shows "Resolved" status in green |
| 5.9 | **← Back** button | Returns to Room List |

Now navigate to Room 101 (no trips):

| # | Action | Expected Result |
|---|--------|----------------|
| 5.10 | All breakers | B1, B2, B3 all green |
| 5.11 | Resolve All button | Greyed out (no open alerts) |
| 5.12 | Alert History | "No alerts recorded for this room" |

---

## PART 6 — Alert Center

Click **Alerts** in the navigation bar.

| # | Action | Expected Result |
|---|--------|----------------|
| 6.1 | Page loads | Alert list on left, detail panel on right ("Select an alert…") |
| 6.2 | Status tab **Open** (default) | Shows remaining open alerts (305, 402 after you resolved 102 above) |
| 6.3 | Click **All** tab | Shows all alerts including the resolved 102 one (greyed/faded) |
| 6.4 | Click **Resolved** tab | Shows only resolved alerts |
| 6.5 | Severity dropdown → **Critical** | Only critical alerts shown |
| 6.6 | Severity dropdown → **All Severities** | Filter cleared |
| 6.7 | Type `305` in room search box | Only room 305 alerts shown |
| 6.8 | Click **×** to clear | All alerts return |
| 6.9 | Click any open alert row | Detail panel shows alert info + numbered steps |
| 6.10 | Click **Acknowledge** in detail panel | Status changes to amber "Acknowledged" |
| 6.11 | Click **Mark Resolved** | Status changes to green "Resolved", row fades out |
| 6.12 | **Acknowledge All (N)** button | Appears when multiple open alerts exist. Click → all become acknowledged |
| 6.13 | Click **Close** in detail panel | Detail panel resets to "Select an alert…" |

---

## PART 7 — Real-Time Updates (Socket.IO)

Open two browser windows side by side: one on Dashboard, one on Alert Center.

| # | Action | Expected Result |
|---|--------|----------------|
| 7.1 | In a terminal, run the trip simulator: | |
| | `Invoke-RestMethod -Method POST -Uri "http://localhost:5000/api/dev/simulate" -ContentType "application/json" -Body '{"room_id":"101","breaker":"B1","status":"TRIPPED"}'` | |
| 7.2 | Dashboard window | Room 101 tile instantly appears as tripped — no page refresh needed |
| 7.3 | Alert Center window | New alert appears at the top of the list |
| 7.4 | Header (both windows) | Alert badge count increases by 1 |
| 7.5 | Badge animation | Red badge does a pop/bounce animation on each new alert |
| 7.6 | Now reset: run simulator with `"status":"ON"` | |
| 7.7 | Dashboard | Room 101 tile returns to green instantly |
| 7.8 | Alert Center | Alert moves to "Resolved" status (if auto_resolve_on_reset = true) |
| 7.9 | Alert badge | Count decrements |

---

## PART 8 — Reports

Click **Reports** in the sidebar.

| # | Action | Expected Result |
|---|--------|----------------|
| 8.1 | Page loads | Weekly Trend bar chart appears (7 days of data) |
| 8.2 | Most Affected Rooms | Bar chart shows rooms 102, 305, 402 with alert counts |
| 8.3 | Most Affected Breakers | Bar chart shows B1 (rooms 102, 402) and B2 (room 305) |
| 8.4 | Alert Event Ledger | Table with Alert ID, Room, Breaker, Severity, Status, Time columns |
| 8.5 | Room filter on ledger | Type `102` → only room 102 events shown |
| 8.6 | Click **×** | Filter clears |
| 8.7 | Pagination | If >20 alerts, Previous/Next buttons appear |
| 8.8 | **Export Excel** button | Browser downloads a `.xlsx` file |
| 8.9 | Open the Excel file | Should have 3 sheets: Event Ledger, Problem Rooms, Problem Breakers |
| 8.10 | **Export PDF** button | Browser downloads a `.pdf` file |
| 8.11 | Open the PDF | Should show FuseGuard title, tables for events and top rooms/breakers |

---

## PART 9 — Settings (Manager only)

Click **Settings** in the sidebar.

| # | Action | Expected Result |
|---|--------|----------------|
| 9.1 | Page loads | 6 settings fields pre-filled with current values |
| 9.2 | System Info panel | Shows: Total Rooms = 24, Total Breakers = 144, current tripped/alert counts |
| 9.3 | Change **Hotel Name** to `"My Hotel"`, click **Save** | Success toast/message, value persists after page refresh |
| 9.4 | Change **Trip Alert Severity** to `Warning`, Save | Now simulate a trip (`/api/dev/simulate`) → new alert shows amber "Warning" not red "Critical" |
| 9.5 | Change it back to `Critical`, Save | Trips again create critical alerts |
| 9.6 | Toggle **Auto-Resolve on Breaker Reset** to `false`, Save | Simulate trip then reset → alert stays Open (not auto-resolved) |
| 9.7 | Toggle back to `true`, Save | Auto-resolve works again |
| 9.8 | Change **Alert Repeat** to `1` minute, Save | Leave an alert open for 1 minute → badge re-animates |
| 9.9 | Change back to `0` (disabled) | No more re-notifications |
| 9.10 | **Resolve All Alerts** button | Confirmation prompt. Click Yes → all open alerts resolved. Badge drops to 0 |

---

## PART 10 — Staff Management (Manager only)

Click **Staff** in the sidebar.

| # | Action | Expected Result |
|---|--------|----------------|
| 10.1 | Page loads | Staff list showing your own account with role badge and "You" label |
| 10.2 | Click **Add Staff** | Modal opens with Name, Email, Password, Role fields |
| 10.3 | Submit empty form | Validation errors shown |
| 10.4 | Enter password with 3 characters | Error: password too short |
| 10.5 | Fill in valid details, Role = **Technician** | Floor number buttons (1, 2, 3, 4) appear |
| 10.6 | Select floors 1 and 2, click **Save** | New staff member appears in list |
| 10.7 | Click **Edit** on the new member | Modal pre-filled with their details |
| 10.8 | Change role to **Front Desk**, save | Role badge updates |
| 10.9 | Click **Delete** on the new member | Inline confirmation — click Confirm |
| 10.10 | Staff member removed | List no longer shows them |
| 10.11 | Try to delete **your own account** | Delete button is greyed out / disabled |

---

## PART 11 — Room Management (Manager only)

Click **Room Management** in the sidebar.

| # | Action | Expected Result |
|---|--------|----------------|
| 11.1 | Page loads | Table listing all 24 rooms with floor number and circuit pills |
| 11.2 | Circuit pills format | Each pill shows "B1: Lights", "B2: AC", "B3: Outlets" etc. (seeded default names) |
| 11.3 | Click **Edit** on Room 101 | Modal opens with Room Display Name, Floor, and 6 circuit name inputs pre-filled |
| 11.4 | Change B1 name to `"Main Lights"`, click **Save Changes** | Modal closes; pill in table updates to "B1: Main Lights" |
| 11.5 | Navigate to Room List | B1 pill for Room 101 shows "Main Lights" (green or red depending on status) |
| 11.6 | Click Room 101 to open detail | B1 breaker card shows "Main Lights" as the primary label |
| 11.7 | Go back to Room Management, edit Room 101, clear B1 name (blank), save | B1 pill falls back to showing "B1" |
| 11.8 | Log out, log in as Technician | Room Management link not visible in sidebar |
| 11.9 | Navigate to `/room-management` directly as Technician | Redirected away (access denied) |

---

## PART 12 — Role-Based Access Control

### 12.1 Create test accounts
In Staff Management, create:
- Email: `tech@hotel.com` / Password: `password123` / Role: Technician / Floors: [1, 2]
- Email: `desk@hotel.com` / Password: `password123` / Role: Front Desk

### 12.2 Test Technician access
Log out (click your name in the header → Sign Out). Log in as `tech@hotel.com`.

| # | Check | Expected |
|---|-------|----------|
| 12.3 | Sidebar | Settings, Staff, and Room Management links are **not visible** |
| 12.4 | Room List | All rooms visible (no floor restriction at this time) |
| 12.5 | Alert Center | All alerts visible; Acknowledge and Resolve buttons present |
| 12.6 | Navigate to `/settings` manually | Redirected or access denied |
| 12.7 | Navigate to `/staff` manually | Redirected or access denied |
| 12.8 | Navigate to `/room-management` manually | Redirected or access denied |

### 12.3 Test Front Desk access
Log out. Log in as `desk@hotel.com`.

| # | Check | Expected |
|---|-------|----------|
| 12.9  | Sidebar | Settings, Staff, and Room Management links are **not visible** |
| 12.10 | Room List | All rooms visible (view only) |
| 12.11 | Alert Center | All alerts visible; Acknowledge/Resolve buttons and Acknowledge All **not present** |
| 12.12 | Open any room detail | **Resolve All** button is **not present** in Room Detail header |
| 12.13 | Navigate to `/settings` manually | Redirected or access denied |
| 12.14 | Navigate to `/room-management` manually | Redirected or access denied |

---

## PART 13 — 404 Page

| # | Action | Expected |
|---|--------|----------|
| 13.1 | Navigate to `http://localhost:5173/unknown-page` | 404 page appears with "Page not found" and "Back to Dashboard" button |
| 13.2 | Click **Back to Dashboard** | Returns to Dashboard |

---

## PART 14 — Heartbeat / ESP32 Offline Detection

*(Only testable with MQTT connected. Skip if no broker configured.)*

| # | Action | Expected |
|---|--------|----------|
| 14.1 | In Settings, set **Heartbeat Timeout** to `15` seconds, Save | |
| 14.2 | Send a heartbeat via MQTT to `fuseguard/rooms/101/heartbeat` | Backend logs: heartbeat received for room 101 |
| 14.3 | Wait 45 seconds without sending another heartbeat | Alert Center shows a **Warning** "Room Node Offline" alert for Room 101 |
| 14.4 | Send another heartbeat | Offline alert auto-resolves within 30 seconds |
| 14.5 | Reset Heartbeat Timeout back to `60` | |

---

## PART 15 — Final Smoke Check

| # | Action | Expected |
|---|--------|----------|
| 15.1 | Log out | Redirects to Login page |
| 15.2 | Navigate to `http://localhost:5173/` without logging in | Redirects to Login page |
| 15.3 | Log back in | All data still intact |
| 15.4 | Refresh any page while logged in | Does not log you out; page reloads correctly |
| 15.5 | Open DevTools Console (F12) | No red JavaScript errors |
| 15.6 | Open DevTools Network tab | No 4xx/5xx API errors on a clean page load |

---

## Quick Reference — Simulator Commands

Run these from PowerShell to simulate ESP32 events without real hardware:

```powershell
# Trip a breaker
Invoke-RestMethod -Method POST -Uri "http://localhost:5000/api/dev/simulate" `
  -ContentType "application/json" `
  -Body '{"room_id":"101","breaker":"B1","status":"TRIPPED"}'

# Reset a breaker
Invoke-RestMethod -Method POST -Uri "http://localhost:5000/api/dev/simulate" `
  -ContentType "application/json" `
  -Body '{"room_id":"101","breaker":"B1","status":"ON"}'

# Trip a different room/breaker
Invoke-RestMethod -Method POST -Uri "http://localhost:5000/api/dev/simulate" `
  -ContentType "application/json" `
  -Body '{"room_id":"203","breaker":"B2","status":"TRIPPED"}'
```
