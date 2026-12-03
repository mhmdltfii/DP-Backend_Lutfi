from app.models.lahan_model import Lahan, Tanaman, db


DEFAULT_LAHAN = [
    {
        "id": "LHN-01",
        "namaLahan": "Blok Subak A",
        "lokasi": "Kabat, Banyuwangi",
        "luas": 2500,
        "jenisTanaman": "Padi Inpari 32",
        "tanggalTanam": "2026-08-15",
        "statusLahan": "Masa Tanam"
    },
    {
        "id": "LHN-02",
        "namaLahan": "Kebun Jagung Gemilang",
        "lokasi": "Rogojampi, Banyuwangi",
        "luas": 1800,
        "jenisTanaman": "Jagung Hibrida",
        "tanggalTanam": "2026-07-10",
        "statusLahan": "Siap Panen"
    },
    {
        "id": "LHN-03",
        "namaLahan": "Lahan Buah Bintaro",
        "lokasi": "Srono, Banyuwangi",
        "luas": 3200,
        "jenisTanaman": "Buah Naga",
        "tanggalTanam": "2026-05-20",
        "statusLahan": "Pengolahan Tanah"
    },
    {
        "id": "LHN-04",
        "namaLahan": "Subak Melati Tiga",
        "lokasi": "Giri, Banyuwangi",
        "luas": 2100,
        "jenisTanaman": "Padi Ciherang",
        "tanggalTanam": "2026-09-01",
        "statusLahan": "Masa Tanam"
    },
    {
        "id": "LHN-05",
        "namaLahan": "Kebun Cabai Makmur",
        "lokasi": "Wongsorejo, Banyuwangi",
        "luas": 1500,
        "jenisTanaman": "Cabai Rawit",
        "tanggalTanam": "2026-06-12",
        "statusLahan": "Siap Panen"
    },
    {
        "id": "LHN-06",
        "namaLahan": "Lahan Semangka pesisir",
        "lokasi": "Muncar, Banyuwangi",
        "luas": 4000,
        "jenisTanaman": "Semangka Non-Biji",
        "tanggalTanam": "2026-08-05",
        "statusLahan": "Masa Tanam"
    },
    {
        "id": "LHN-07",
        "namaLahan": "Kebun Jeruk Keprok",
        "lokasi": "Tegaldlimo, Banyuwangi",
        "luas": 2800,
        "jenisTanaman": "Jeruk Siam",
        "tanggalTanam": "2026-04-18",
        "statusLahan": "Siap Panen"
    },
    {
        "id": "LHN-08",
        "namaLahan": "Blok Sawah Lemahbangkulon",
        "lokasi": "Singojuruh, Banyuwangi",
        "luas": 3500,
        "jenisTanaman": "Padi IPB 3S",
        "tanggalTanam": "2026-10-02",
        "statusLahan": "Pengolahan Tanah"
    },
    {
        "id": "LHN-09",
        "namaLahan": "Lahan Bawang Merah Utama",
        "lokasi": "Licin, Banyuwangi",
        "luas": 1200,
        "jenisTanaman": "Bawang Merah",
        "tanggalTanam": "2026-09-15",
        "statusLahan": "Masa Tanam"
    },
    {
        "id": "LHN-10",
        "namaLahan": "Kebun Kedelai Subur",
        "lokasi": "Glagah, Banyuwangi",
        "luas": 1900,
        "jenisTanaman": "Kedelai Anjasmoro",
        "tanggalTanam": "2026-03-30",
        "statusLahan": "Status Bera"
    }
]


class LahanRepository:

    def __init__(self):
        pass

    def seed_initial_data(self):
        if Lahan.query.count() == 0:
            try:
                for item in DEFAULT_LAHAN:
                    lahan = Lahan(
                        id=item["id"],
                        namaLahan=item["namaLahan"],
                        lokasi=item["lokasi"],
                        luas=item["luas"]
                    )

                    db.session.add(lahan)

                    tanaman = Tanaman(
                        jenisTanaman=item["jenisTanaman"],
                        tanggalTanam=item["tanggalTanam"],
                        statusLahan=item["statusLahan"],
                        lahan_id=item["id"]
                    )

                    db.session.add(tanaman)

                db.session.commit()

            except Exception:
                db.session.rollback()
                raise

    def get_all(self, status=None, search=None, page=None, limit=None):
        query = Lahan.query

        if status:
            query = query.join(Lahan.tanaman_list).filter(Tanaman.statusLahan == status)

        if search:
            query = query.filter(
                (Lahan.namaLahan.ilike(f"%{search}%")) | 
                (Lahan.lokasi.ilike(f"%{search}%"))
            )

        if page and limit:
            query = query.offset((page - 1) * limit).limit(limit)

        return query.all()

    def get_by_id(self, lahan_id):
        return db.session.get(Lahan, lahan_id)

    def generate_id(self):
        lahan_list = Lahan.query.all()

        nomor_terbesar = 0

        for lahan in lahan_list:
            try:
                nomor = int(lahan.id.split("-")[1])
                nomor_terbesar = max(nomor_terbesar, nomor)
            except (ValueError, IndexError):
                continue

        return f"LHN-{str(nomor_terbesar + 1).zfill(2)}"

    def create(self, namaLahan, lokasi, luas,
               jenisTanaman, tanggalTanam, statusLahan):

        try:
            new_id = self.generate_id()

            new_lahan = Lahan(
                id=new_id,
                namaLahan=namaLahan,
                lokasi=lokasi,
                luas=int(luas)
            )

            db.session.add(new_lahan)

            new_tanaman = Tanaman(
                jenisTanaman=jenisTanaman,
                tanggalTanam=tanggalTanam,
                statusLahan=statusLahan,
                lahan_id=new_id
            )

            db.session.add(new_tanaman)
            db.session.commit()

            return new_lahan

        except Exception:
            db.session.rollback()
            raise

    def update(self, lahan_id, namaLahan, lokasi, luas,
               jenisTanaman, tanggalTanam, statusLahan):

        try:
            lahan = self.get_by_id(lahan_id)

            if not lahan:
                return None

            lahan.namaLahan = namaLahan
            lahan.lokasi = lokasi
            lahan.luas = int(luas)

            if lahan.tanaman_list:
                tanaman = lahan.tanaman_list[0]
            else:
                tanaman = Tanaman(lahan_id=lahan_id)
                db.session.add(tanaman)

            tanaman.jenisTanaman = jenisTanaman
            tanaman.tanggalTanam = tanggalTanam
            tanaman.statusLahan = statusLahan

            db.session.commit()

            return lahan

        except Exception:
            db.session.rollback()
            raise

    def delete(self, lahan_id):

        try:
            lahan = self.get_by_id(lahan_id)

            if not lahan:
                return False

            for tanaman in list(lahan.tanaman_list):
                db.session.delete(tanaman)

            db.session.delete(lahan)
            db.session.commit()

            return True

        except Exception:
            db.session.rollback()
            raise