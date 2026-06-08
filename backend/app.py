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
    app.register_blueprint(auth_bp)
    app.register_blueprint(rooms_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(staff_bp)

    # Dev-only simulate endpoint
    if app.config.get("DEBUG"):
        from routes.dev import dev_bp
        app.register_blueprint(dev_bp)

    return app


app = create_app()

if __name__ == "__main__":
    # Start MQTT listener only if a broker host is configured
    if app.config.get("MQTT_BROKER_HOST"):
        from services.mqtt_listener import MQTTListener
        MQTTListener(app).start()

    # Alert repeater — re-notifies clients about stale open alerts
    from services.alert_repeater import AlertRepeater
    AlertRepeater(app).start()

    # socketio.run replaces app.run — required for WebSocket support
    socketio.run(app, port=5000, debug=True, allow_unsafe_werkzeug=True)
