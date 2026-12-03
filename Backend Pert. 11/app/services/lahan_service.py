class LahanService:

    def __init__(self, repo):
        self.repo = repo

    def fetch_all_lahan(self):
        return self.repo.get_all()

    def get_lahan_details(self, lahan_id):
        lahan = self.repo.get_by_id(lahan_id)

        if not lahan:
            return {"error": "Data lahan tidak ditemukan"}, 404

        return {"status": "success", "data": lahan}, 200

    def add_new_lahan(self, data):

        if not data:
            return {"error": "Data tidak boleh kosong"}, 400

        namaLahan = data.get("namaLahan")
        lokasi = data.get("lokasi")

        if not namaLahan or not namaLahan.strip():
            return {"error": "Nama lahan wajib diisi"}, 400

        if not lokasi or not lokasi.strip():
            return {"error": "Lokasi lahan wajib diisi"}, 400

        try:
            luas_val = int(data.get("luas", 0))

            if luas_val <= 0:
                return {"error": "Luas lahan harus lebih besar dari 0"}, 400

        except (ValueError, TypeError):
            return {"error": "Luas lahan harus berupa angka valid"}, 400

        created = self.repo.create(
            namaLahan=namaLahan.strip(),
            lokasi=lokasi.strip(),
            luas=luas_val,
            jenisTanaman=data.get("jenisTanaman") or "-",
            tanggalTanam=data.get("tanggalTanam") or "-",
            statusLahan=data.get("statusLahan") or "Status Bera"
        )

        return {
            "status": "success",
            "data": created
        }, 201

    def update_existing_lahan(self, lahan_id, data):

        if not data:
            return {"error": "Data tidak boleh kosong"}, 400

        lahan = self.repo.get_by_id(lahan_id)

        if not lahan:
            return {"error": "Data lahan tidak ditemukan"}, 404

        namaLahan = data.get("namaLahan", lahan.namaLahan)
        lokasi = data.get("lokasi", lahan.lokasi)
        luas = data.get("luas", lahan.luas)

        if not namaLahan or not namaLahan.strip():
            return {"error": "Nama lahan wajib diisi"}, 400

        if not lokasi or not lokasi.strip():
            return {"error": "Lokasi lahan wajib diisi"}, 400

        try:
            luas_val = int(luas)

            if luas_val <= 0:
                return {"error": "Luas lahan harus lebih besar dari 0"}, 400

        except (ValueError, TypeError):
            return {"error": "Luas lahan harus berupa angka valid"}, 400

        data_lama = lahan.to_dict()

        updated = self.repo.update(
            lahan_id=lahan_id,
            namaLahan=namaLahan.strip(),
            lokasi=lokasi.strip(),
            luas=luas_val,
            jenisTanaman=data.get(
                "jenisTanaman", data_lama["jenisTanaman"]
            ),
            tanggalTanam=data.get(
                "tanggalTanam", data_lama["tanggalTanam"]
            ),
            statusLahan=data.get(
                "statusLahan", data_lama["statusLahan"]
            )
        )

        if not updated:
            return {"error": "Data lahan tidak ditemukan"}, 404

        return {
            "status": "success",
            "data": updated
        }, 200

    def delete_lahan_by_id(self, lahan_id):

        success = self.repo.delete(lahan_id)

        if not success:
            return {
                "error": "Data lahan tidak ditemukan"
            }, 404

        return {
            "status": "success",
            "message": "Data lahan berhasil dihapus"
        }, 200