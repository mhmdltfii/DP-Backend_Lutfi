import os
import logging
from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.models.lahan_model import db, Lahan, Tanaman
from app.repositories.lahan_repo import LahanRepository
from app.routes.lahan_routes import lahan_bp
from app.routes.v1.admin_routes import admin_bp
from app.routes.advanced_lahan_routes import advanced_lahan_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.validation_routes import val_bp
from app.utils.error_handlers import register_error_handlers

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
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)

    # Mengikat instance SQLAlchemy (MySQL) ke aplikasi Flask
    db.init_app(app)

    # Registrasi Blueprint
    app.register_blueprint(lahan_bp)           # CRUD Dasar Lahan
    app.register_blueprint(admin_bp)           # CRUD Admin Lahan (Service-Repository)
    app.register_blueprint(advanced_lahan_bp)  # Advanced API: Paginasi & Transaksi (Pertemuan 8)
    app.register_blueprint(mongo_bp)           # NoSQL MongoDB: Activity Logs (Pertemuan 9)
    app.register_blueprint(val_bp)             # Validasi Data (Pertemuan 10)

    register_error_handlers(app)

    # Otomatis membuat tabel di MySQL & mengisi data awal jika belum tersedia
    with app.app_context():
        db.create_all()
        repo = LahanRepository()
        repo.seed_initial_data()

    return app