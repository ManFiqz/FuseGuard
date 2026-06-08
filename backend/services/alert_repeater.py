"""
Background thread: re-notifies connected clients about alerts that remain open
beyond the configured alert_repeat_minutes threshold.

Does NOT create new alerts — it re-emits the existing alert via Socket.IO so
the dashboard badge and alert list stay current without DB noise.
Setting value 0 (default) disables the feature entirely.
"""

import logging
import threading
import time
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

_CHECK_INTERVAL = 60  # seconds between each sweep


class AlertRepeater:
    def __init__(self, app):
        self.app = app
        # {alert_id: datetime of last notification sent}
        self._last_notified: dict = {}

    def start(self):
        t = threading.Thread(target=self._loop, daemon=True, name="alert-repeater")
        t.start()
        logger.info("Alert repeater thread started")

    def _loop(self):
        while True:
            time.sleep(_CHECK_INTERVAL)
            self._sweep()

    def _sweep(self):
        try:
            with self.app.app_context():
                from models import Alert, Setting
                from extensions import socketio

                row = Setting.query.filter_by(key="alert_repeat_minutes").first()
                repeat_minutes = int(row.value) if row else 0
                if repeat_minutes <= 0:
                    return

                threshold = timedelta(minutes=repeat_minutes)
                now = datetime.utcnow()
                cutoff = now - threshold

                open_alerts = Alert.query.filter(
                    Alert.status == "open",
                    Alert.created_at <= cutoff,
                ).all()

                for alert in open_alerts:
                    last = self._last_notified.get(alert.id)
                    if last is None or (now - last) >= threshold:
                        socketio.emit("new_alert", alert.to_dict())
                        self._last_notified[alert.id] = now
                        logger.info(
                            "Re-notified alert %s (open for >%dm)", alert.id, repeat_minutes
                        )

                # Clean up resolved alerts from memory
                live_ids = {a.id for a in open_alerts}
                self._last_notified = {
                    k: v for k, v in self._last_notified.items() if k in live_ids
                }

        except Exception as exc:
            logger.error("Alert repeater sweep error: %s", exc)
