from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Petani(db.Model):
    __tablename__ = 'petani'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_petani = db.Column(db.String(100), nullable=False)
    no_hp = db.Column(db.String(20), nullable=False)

    lahan_list = db.relationship('Lahan', backref='petani', lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "namaPetani": self.nama_petani,
            "noHp": self.no_hp
        }

class Lahan(db.Model):
    __tablename__ = 'data_lahan'

    id = db.Column(db.String(10), primary_key=True)
    namaLahan = db.Column(db.String(100), nullable=False)
    lokasi = db.Column(db.String(100), nullable=False)
    luas = db.Column(db.Integer, nullable=False)
    petani_id = db.Column(db.Integer, db.ForeignKey('petani.id'), nullable=True)

    tanaman_list = db.relationship('Tanaman', backref='lahan', lazy=True)

    def to_dict(self):
        tanaman_utama = self.tanaman_list[0] if self.tanaman_list else None
        
        return {
            "id": self.id,
            "namaLahan": self.namaLahan,
            "lokasi": self.lokasi,
            "luas": self.luas,
            "jenisTanaman": tanaman_utama.jenisTanaman if tanaman_utama else "-",
            "tanggalTanam": tanaman_utama.tanggalTanam if tanaman_utama else "-",
            "statusLahan": tanaman_utama.statusLahan if tanaman_utama else "Status Bera"
        }

class Tanaman(db.Model):
    __tablename__ = 'tanaman'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    jenisTanaman = db.Column(db.String(100), nullable=False)
    tanggalTanam = db.Column(db.String(10), nullable=False)
    statusLahan = db.Column(db.String(50), nullable=False)
    lahan_id = db.Column(db.String(10), db.ForeignKey('data_lahan.id'), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "jenisTanaman": self.jenisTanaman,
            "tanggalTanam": self.tanggalTanam,
            "statusLahan": self.statusLahan,
            "lahanId": self.lahan_id
        }

    