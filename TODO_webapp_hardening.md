# Webapp hardening — follow-up items

Deferred from the web feature pass (PDF export, email notifications, breaker
history, incident reports) so we can move on to mobile. Revisit these before
calling the web side fully done.

1. **Silent failure on rejection email.** In `backend/routes/incidents.py`,
   the call to `notify_report_rejected()` inside `review_incident_report()`
   is wrapped in a bare `try/except Exception: pass`. If sending fails (bad
   SMTP creds, network issue), there's no log entry — it just disappears.
   Fix: log the exception (`logger.error(...)`) instead of swallowing it.

2. **No rollback on DB commits in incidents.py.** `db.session.commit()` calls
   in `submit_incident_report`, `review_incident_report`, and
   `upload_incident_photo` have no surrounding try/except/rollback. A failed
   commit (constraint violation, DB connection drop) could leave the session
   in a bad state for the next request.

3. **No status-transition guard on report review.** `review_incident_report`
   doesn't check whether a report is already `approved`/`rejected` before
   processing a new decision — an already-reviewed report can be silently
   re-reviewed and overwritten. Should reject (400) if `status !=
   "pending_review"`.

4. **Loose validation on `submit_incident_report`.** Bad/non-numeric
   `downtimeMinutes` is silently coerced to `None` instead of being rejected
   with a 400. Also no existence check that the alert's `room_id`/
   `breaker_label` are still valid before copying them onto the report.

5. **Zero test coverage for new features.** `tests/` (`test_alert_engine.py`,
   `test_api.py`, `conftest.py`) has no tests for: incident report
   submit/review, PDF export, SMTP notifications, or the breaker maintenance
   history endpoint. Worth adding at least happy-path + one failure-path test
   per feature.

None of these are blocking — the features work correctly end-to-end as-is.
This is a hardening/cleanup pass for later.
