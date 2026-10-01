import os
from flask import Flask
from flask_cors import CORS
from extensions import db, migrate, jwt, socketio
from config import config_map


def create_app():
    app = Flask(__name__)

    env = os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_map.get(env, config_map["development"]))

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    socketio.init_app(app)

    # Import models so Flask-Migrate can detect all tables
    import models  # noqa: F401

    from routes.auth import auth_bp
    from routes.rooms import rooms_bp
    from routes.alerts import alerts_bp
    from routes.reports import reports_bp
    from routes.settings import settings_bp
    from routes.staff import staff_bp
    from routes.incidents import incidents_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(rooms_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(incidents_bp)

    # Dev-only simulate endpoint
    if app.config.get("DEBUG"):
        from routes.dev import dev_bp
        app.register_blueprint(dev_bp)

    # Auto-migrate: add name column to circuit_breakers if upgrading from older DB
    try:
        from sqlalchemy import text, inspect as sa_inspect
        with app.app_context():
            inspector = sa_inspect(db.engine)
            if "circuit_breakers" in inspector.get_table_names():
                existing_cols = [c["name"] for c in inspector.get_columns("circuit_breakers")]
                if "name" not in existing_cols:
                    with db.engine.connect() as conn:
                        conn.execute(text("ALTER TABLE circuit_breakers ADD COLUMN name VARCHAR(100)"))
                        conn.commit()
    except Exception:
        pass

    # Auto-migrate: create incident_reports table if it doesn't exist yet
    try:
        with app.app_context():
            inspector = sa_inspect(db.engine)
            if "incident_reports" not in inspector.get_table_names():
                db.create_all()
    except Exception:
        pass

    return app


app = create_app()

if __name__ == "__main__":
    if app.config.get("MQTT_BROKER_HOST"):
        from services.mqtt_listener import MQTTListener
        MQTTListener(app).start()

    from services.alert_repeater import AlertRepeater
    AlertRepeater(app).start()

    # use_reloader=False prevents two processes starting with the same MQTT client ID
    socketio.run(app, host="0.0.0.0", port=5000, debug=True, use_reloader=False, allow_unsafe_werkzeug=True)
