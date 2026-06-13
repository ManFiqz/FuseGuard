# FuseGuard – Staff User Manual

**Version 1.0 · Hotel Electrical Monitoring System**

---

## Table of Contents

1. [What is FuseGuard?](#1-what-is-fuseguard)
2. [Accessing the Dashboard](#2-accessing-the-dashboard)
3. [User Roles](#3-user-roles)
4. [Dashboard Overview](#4-dashboard-overview)
5. [Alert Center](#5-alert-center)
6. [Room List](#6-room-list)
7. [Room Detail](#7-room-detail)
8. [Reports](#8-reports)
9. [Room Management (Manager Only)](#9-room-management-manager-only)
10. [Staff Management (Manager Only)](#10-staff-management-manager-only)
11. [Settings (Manager Only)](#11-settings-manager-only)
12. [What To Do When an Alert Fires](#12-what-to-do-when-an-alert-fires)
13. [Common Issues & FAQs](#13-common-issues--faqs)

---

## 1. What is FuseGuard?

FuseGuard monitors the electrical distribution board (fuse box) in every hotel room 24 hours a day, 7 days a week.

A small device (ESP32) is installed next to each room's fuse box. When a Miniature Circuit Breaker (MCB) trips — cutting power to the air conditioner, lights, sockets, or other circuits — FuseGuard immediately detects the change and sends an alert to the dashboard, so maintenance staff can respond without waiting for a guest complaint.

**Key benefits:**
- Instant alerts when a breaker trips, before guests call the front desk
- Clear room-by-room view of which circuit has failed
- Full alert history for maintenance reporting
- Automatic resolution when the breaker is reset

---

## 2. Accessing the Dashboard

Open a web browser on any device connected to the hotel's network and go to:

```
http://<server-address>
```

*(Your IT department or system administrator will provide the exact address.)*

### Login

1. Enter your **Email Address** and **Password**.
2. Click **Sign In**.
3. Use the **Show / Hide** button on the password field if you need to verify what you typed.

If you forget your password, ask a Manager to reset it in the Staff Management page.

---

## 3. User Roles

| Role | What they can do |
|------|-----------------|
| **Manager** | Full access — view all rooms, manage alerts, view reports, manage staff accounts, change system settings |
| **Technician** | View and manage alerts for their assigned floors only; cannot access Staff or Settings |
| **Front Desk** | View-only access to room status and alerts; cannot resolve or modify anything |

Your role is assigned by a Manager when your account is created.

---

## 4. Dashboard Overview

The Dashboard is the first page you see after logging in.

```
┌─────────────────────────────────────────────────────┐
│  FuseGuard             [Alerts 3]  [John D ▾]        │
├─────────────────────────────────────────────────────┤
│  Dashboard  │  Rooms  │  Alerts  │  Reports  │  ... │
├─────────────────────────────────────────────────────┤
│                                                     │
│   Rooms: 12    Active Alerts: 3    Tripped: 2       │
│   ─────────    ───────────────     ──────────       │
│                                                     │
│  [ Room List — recent events ]                      │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**Summary tiles at the top:**

| Tile | Meaning |
|------|---------|
| Total Rooms | Number of monitored rooms in the system |
| Active Alerts | Open or acknowledged alerts requiring attention |
| Tripped Breakers | Rooms currently reporting at least one tripped circuit |
| Online Rooms | ESP32 devices successfully reporting in |

**Alert badge:** If there are active alerts, a red number badge appears on the **Alerts** button in the top navigation bar. This updates in real-time — no need to refresh.

---

## 5. Alert Center

**Navigation:** Click **Alerts** in the top navigation bar.

The Alert Center shows all alerts from every monitored room.

### Filtering Alerts

- **Status tabs:** Filter by `All`, `Open`, `Acknowledged`, or `Resolved`.
- **Severity dropdown:** Show only `Critical`, `Warning`, or `Info` alerts.
- **Room search:** Type a room number to filter to that room.

### Alert Severity Levels

| Severity | Colour | Meaning |
|----------|--------|---------|
| Critical | Red | Breaker has tripped — circuit is off |
| Warning  | Amber | Room node offline or partial issue |
| Info     | Blue  | General informational event |

### Alert Status

| Status | Meaning |
|--------|---------|
| Open | New alert — no one has looked at it yet |
| Acknowledged | A staff member has seen it and is working on it |
| Resolved | The problem has been fixed |

### Actions

- **Acknowledge** — Click to mark that you are aware and handling the issue. This changes status from *Open* to *Acknowledged*.
- **Resolve** — Click when the problem is fully fixed (breaker reset, circuit restored). This closes the alert.
- **Acknowledge All** — Acknowledge all open alerts at once (appears when open alerts exist).

### Detail Panel

Click any alert row to open the Detail Panel on the right side. It shows:
- Alert title, room, breaker, and timestamp
- Severity and status
- Step-by-step suggested actions for the maintenance technician

---

## 6. Room List

**Navigation:** Click **Rooms** in the navigation bar.

The Room List shows all monitored rooms with their current status.

### Status Indicators

| Colour | Status | Meaning |
|--------|--------|---------|
| Green dot | Normal | All breakers are ON |
| Red dot | Tripped | At least one breaker has tripped |
| Amber dot | Warning | Partial issue or offline |

### Breaker Pills

Each room row shows small coloured pills for each circuit. Pills display the circuit's
friendly name if one has been set (e.g. **Lights**, **AC**, **Outlets**), or the label
(B1, B2 …) if no name has been assigned yet.

- **Green pill** = breaker ON (circuit active)
- **Red pill** = breaker TRIPPED (circuit off)

### Floor Filter

Use the **Floor** dropdown to show only rooms on a specific floor.

### Searching

Type in the search box to filter by room number or name. Click **×** to clear.

Click any room row to open the **Room Detail** page.

---

## 7. Room Detail

**Navigation:** Click any room in the Room List.

The Room Detail page shows live status for one room.

### Breaker Panel

Each MCB is shown as a card:
- **Green glowing dot** = ON (circuit active)
- **Red glowing dot** = TRIPPED (circuit off, needs attention)

The breaker panel updates automatically in real-time when the ESP32 reports a change.

### Open Alerts Sidebar

Shows any currently unresolved alerts for this room.

### Alert History Table

Shows the last 10 alerts for the room, including breaker, severity, status, and timestamp.

### Resolve All

Click **Resolve All (N)** to resolve all open alerts for this room at once. Use this
after you have reset all tripped breakers and confirmed power is restored.

> This button is only visible to **Manager** and **Technician** accounts. Front Desk
> staff have view-only access and cannot resolve alerts.

---

## 8. Reports

**Navigation:** Click **Reports** in the navigation bar.

### Weekly Trend Chart

Shows a bar chart of alert volume over the past 7 days. Use this to spot patterns — for example, if alerts are consistently happening on weekends, it may indicate HVAC overload.

### Most Affected Rooms

A bar chart showing which rooms have generated the most alerts. High-frequency rooms may need electrical inspection.

### Most Affected Breakers

A bar chart showing which circuit types trip most often (e.g. AC circuits, lighting, sockets).

### Alert Event Ledger

A paginated table of all alert events. You can filter by room and page through the history.

### Export

- **Export Excel (.xlsx)** — Downloads a spreadsheet of the alert ledger, suitable for monthly reporting or attaching to maintenance records.
- **Export PDF** — Downloads a PDF version of the same report.

---

## 9. Room Management (Manager Only)

**Navigation:** Click **Room Management** in the sidebar.

The Room Management page lets managers configure how rooms and circuits are labelled
across the dashboard.

### Viewing Rooms

The page shows a table of all monitored rooms with their floor number and current
circuit labels.

### Editing a Room

1. Click **Edit** on any room row.
2. A modal opens with the following fields:
   - **Room Display Name** — the name shown in the Room List and Room Detail headers
   - **Floor** — the floor number used for filtering
   - **Circuit Names** — one text field per circuit (B1–B6). Enter a friendly name
     such as "Lights", "AC", "Bathroom". Leave blank to show the label (B1, B2 …).
3. Click **Save Changes**.

Changes take effect immediately across the dashboard — the Room List breaker pills and
Room Detail breaker cards update without a page refresh.

---

## 10. Staff Management (Manager Only)

**Navigation:** Click **Staff** in the sidebar.

### Adding a New Staff Member

1. Click **Add Staff**.
2. Fill in the name, email, password, and role.
3. For **Technician** role, select which floors they are responsible for using the numbered floor buttons.
4. Click **Save**.

### Editing a Staff Member

Click the **Edit** button on any staff row to change their name, role, floor assignments, or password.

> Leave the password field blank when editing if you do not want to change the password.

### Deleting a Staff Member

Click **Delete** on any row, then confirm. You cannot delete your own account.

### Roles

| Role | Description |
|------|-------------|
| Manager | Full system access |
| Technician | Assigned floors only; receives alerts for their floors |
| Front Desk | View-only; can see room status but cannot take action |

---

## 11. Settings (Manager Only)

**Navigation:** Click **Settings** in the navigation bar.

| Setting | Description |
|---------|-------------|
| Hotel Name | Name shown in reports and exports |
| Trip Alert Severity | Default severity level assigned to new trip alerts (Critical / Warning) |
| Auto-Resolve on Breaker Reset | When enabled, alerts are automatically resolved when a tripped breaker resets to ON |
| Alert Repeat (minutes) | If set, re-alerts after this many minutes if an alert stays open (0 = disabled) |
| Heartbeat Timeout (seconds) | How long before a silent ESP32 triggers a "Room Node Offline" alert (default: 60) |
| Offline Alert Enabled | Toggle whether ESP32 offline events create alerts |

### System Info

The Settings page also shows:
- Server uptime
- Database name
- Total counts of rooms, breakers, alerts, and users

### Resolve All Alerts

An emergency button to resolve **all** open alerts system-wide. Use with caution.

---

## 12. What To Do When an Alert Fires

### Breaker Tripped Alert (Critical)

1. Check the **Alert Center** — note the room number and breaker label (e.g. B1 = AC circuit).
2. **Acknowledge** the alert so other staff know someone is handling it.
3. Go to the room and check the distribution board.
4. Identify the tripped MCB and determine the cause (overload, fault, guest behaviour).
5. Reset the MCB by switching it fully off, then back on.
6. Confirm power is restored to the circuit.
7. Return to the dashboard and **Resolve** the alert (or use **Resolve All** from the Room Detail page).
8. If the breaker trips again immediately, do not reset it — call a licensed electrician.

### Room Node Offline Alert (Warning)

This alert means the ESP32 in that room has stopped sending data.

1. Check the Alert Center for the affected room.
2. Acknowledge the alert.
3. Visit the room and check:
   - Is the ESP32 powered on? (LED lights should be visible)
   - Is the hotel Wi-Fi reachable from that room?
   - Has the ESP32 rebooted? (it will reconnect automatically within ~60 seconds)
4. If the ESP32 is off, check the USB power supply.
5. Once the ESP32 reconnects and sends a heartbeat, the alert resolves automatically.
6. If the ESP32 cannot reconnect, contact the system administrator.

---

## 13. Common Issues & FAQs

**Q: The dashboard shows a room as "Tripped" but the guest says power is fine.**  
A: The reed switch magnet may have shifted out of position. Visit the room and check the magnet alignment on the MCB lever. If power is truly on but the dashboard shows TRIPPED, the magnet has moved too far from the switch.

**Q: I resolved an alert but it came back immediately.**  
A: The breaker likely tripped again. This could indicate a persistent fault (e.g. faulty appliance, overloaded circuit). Investigate the connected equipment and call a licensed electrician if needed.

**Q: Alerts are not appearing on my device but a colleague can see them.**  
A: Check your internet connection. The dashboard uses real-time updates (WebSocket) — a lost connection means you won't receive live events. Refresh the page to reconnect.

**Q: I can't log in.**  
A: Check your email and password are correct. Use the "Show" button to verify your password. If you still can't log in, ask a Manager to check or reset your account in Staff Management.

**Q: The "Resolve All" button is greyed out.**  
A: There are no open alerts for that room. The button only activates when there are unresolved alerts.

**Q: A technician says they can't see a room.**  
A: Technicians only see rooms on their assigned floors. A Manager needs to edit the technician's profile and add the correct floor numbers.

---

*FuseGuard is developed and maintained by the hotel's engineering team. For technical support, contact your system administrator.*
