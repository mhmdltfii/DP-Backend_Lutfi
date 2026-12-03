import os
from datetime import timedelta

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:@localhost:3306/db_agromanage'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi NoSQL MongoDB (Pertemuan 9)
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_agromanage_logs')

    # Konfigurasi Keamanan JWT — AgroManage
    # Wajib minimal 32 karakter (256-bit) untuk algoritma HS256 pada produksi
    JWT_SECRET_KEY = os.getenv(
        'JWT_SECRET_KEY',
        'agromanage-super-secret-jwt-key-2026-min32chars'
    )

    # Masa berlaku access token (2 jam untuk sesi operasional lapangan/admin)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)