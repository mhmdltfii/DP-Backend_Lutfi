import logging
import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from app.config import Config
from app.models.lahan_model import Lahan, Tanaman, db
from app.models.user_lahan_model import UserLahan
from app.repositories.lahan_repo import LahanRepository
from app.routes.advanced_lahan_routes import advanced_lahan_bp
from app.routes.auth_jwt_routes import auth_bp
from app.routes.lahan_routes import lahan_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.v1.admin_routes import admin_bp
from app.routes.validation_routes import val_bp
from app.utils.error_handlers import register_error_handlers

jwt = JWTManager()


def register_jwt_callbacks(jwt_manager):
    @jwt_manager.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token otorisasi diperlukan: {reason}"
        }), 401

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token JWT tidak valid: {reason}"
        }), 401

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Token JWT telah kedaluwarsa, silakan login ulang"
        }), 401


def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def create_app():
    configure_logging()

    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)

    # Mengikat instance SQLAlchemy (MySQL) & JWTManager ke aplikasi Flask
    db.init_app(app)
    jwt.init_app(app)
    register_jwt_callbacks(jwt)

    # Registrasi Blueprint
    app.register_blueprint(lahan_bp)           # CRUD Dasar Lahan
    app.register_blueprint(admin_bp)           # CRUD Admin Lahan (Service-Repository)
    app.register_blueprint(advanced_lahan_bp)  # Advanced API: Paginasi & Transaksi (Pertemuan 8)
    app.register_blueprint(mongo_bp)           # NoSQL MongoDB: Activity Logs (Pertemuan 9)
    app.register_blueprint(val_bp)             # Validasi Marshmallow (Pertemuan 10)
    app.register_blueprint(auth_bp)            # JWT Auth: Register, Login, Profile, RBAC (Pertemuan 11)

    register_error_handlers(app)

    # Otomatis membuat tabel di MySQL & mengisi data awal jika belum tersedia
    with app.app_context():
        db.create_all()
        repo = LahanRepository()
        repo.seed_initial_data()

    return app