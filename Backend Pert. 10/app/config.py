import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:@localhost:3306/db_agromanage'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi NoSQL MongoDB (Pertemuan 9)
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_agromanage_logs')