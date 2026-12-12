from flask import Flask, jsonify, send_from_directory
from pathlib import Path
from flask_cors import CORS

from app.config import Config
from app.extensions import db, jwt, migrate, mail


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    frontend_dir = Path(app.root_path).parent / "frontend"

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    from app.routes.auth import auth_bp
    from app.routes.patients import patients_bp
    from app.routes.doctors import doctors_bp
    from app.routes.appointments import appointments_bp
    from app.routes.admin import admin_bp
    from app.routes.consultations import consultations_bp
    from app.routes.pharmacy import pharmacy_bp
    from app.routes.billing import billing_bp
    from app.routes.laboratory import laboratory_bp
    from app.routes.notifications import notifications_bp
    from app.routes.reports import reports_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(patients_bp, url_prefix="/api/patients")
    app.register_blueprint(doctors_bp, url_prefix="/api/doctors")
    app.register_blueprint(appointments_bp, url_prefix="/api/appointments")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(consultations_bp, url_prefix="/api/consultations")
    app.register_blueprint(pharmacy_bp, url_prefix="/api/pharmacy")
    app.register_blueprint(billing_bp, url_prefix="/api/billing")
    app.register_blueprint(laboratory_bp, url_prefix="/api/laboratory")
    app.register_blueprint(notifications_bp, url_prefix="/api/notifications")
    app.register_blueprint(reports_bp, url_prefix="/api/reports")

    @app.get("/")
    def frontend_index():
        return send_from_directory(frontend_dir, "index.html")

    @app.get("/frontend/<path:filename>")
    def frontend_assets(filename):
        return send_from_directory(frontend_dir, filename)

    @app.get("/api")
    def api_index():
        return jsonify(
            name="Smart Hospital Management API",
            status="running",
            health="/api/health",
            documentation="/api",
        )

    @app.get("/api/health")
    def health():
        return jsonify(status="healthy")

    @app.errorhandler(404)
    def not_found(error):
        return jsonify(error="Resource not found"), 404

    @app.errorhandler(422)
    def invalid_json(error):
        return jsonify(error="Invalid request data"), 422

    with app.app_context():
        db.create_all()

    return app
