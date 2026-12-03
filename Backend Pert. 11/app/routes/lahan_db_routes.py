from flask import Blueprint, jsonify, request

from app.models.lahan_model import Lahan, db

lahan_db_bp = Blueprint("lahan_db", __name__, url_prefix="/api/v1/db/lahan")


@lahan_db_bp.route("", methods=["GET"])
def get_all_lahan():
    items = Lahan.query.all()
    return jsonify(
        {"status": "success", "data": [item.to_dict() for item in items]}
    ), 200


@lahan_db_bp.route("/<string:lahan_id>", methods=["GET"])
def get_lahan_by_id(lahan_id):
    item = db.session.get(Lahan, lahan_id)
    if not item:
        return jsonify({"status": "fail", "message": "Data lahan tidak ditemukan"}), 404
    return jsonify({"status": "success", "data": item.to_dict()}), 200


@lahan_db_bp.route("", methods=["POST"])
def create_lahan():
    data = request.get_json()
    if not data or not data.get("namaLahan") or not data.get("lokasi"):
        return jsonify({"status": "fail", "message": "Nama lahan dan lokasi wajib diisi"}), 400

    total_count = Lahan.query.count()
    new_id = f"LHN-{str(total_count + 1).zfill(2)}"

    new_item = Lahan(
        id=new_id,
        namaLahan=data["namaLahan"],
        lokasi=data["lokasi"],
        luas=int(data.get("luas", 0)),
        jenisTanaman=data.get("jenisTanaman", "-"),
        tanggalTanam=data.get("tanggalTanam", "-"),
        statusLahan=data.get("statusLahan", "Status Bera")
    )
    db.session.add(new_item)
    db.session.commit()
    return jsonify(
        {
            "status": "success",
            "message": "Data lahan tersimpan di DB",
            "data": new_item.to_dict(),
        }
    ), 201


@lahan_db_bp.route("/<string:lahan_id>", methods=["PUT"])
def update_lahan(lahan_id):
    item = Lahan.query.get(lahan_id)
    if not item:
        return jsonify({"status": "fail", "message": "Data lahan tidak ditemukan"}), 404
    
    data = request.get_json()
    item.namaLahan = data.get("namaLahan", item.namaLahan)
    item.lokasi = data.get("lokasi", item.lokasi)
    item.luas = int(data.get("luas", item.luas))
    item.jenisTanaman = data.get("jenisTanaman", item.jenisTanaman)
    item.tanggalTanam = data.get("tanggalTanam", item.tanggalTanam)
    item.statusLahan = data.get("statusLahan", item.statusLahan)
    
    db.session.commit()
    return jsonify(
        {
            "status": "success",
            "message": "Data lahan berhasil diperbarui",
            "data": item.to_dict(),
        }
    ), 200


@lahan_db_bp.route("/<string:lahan_id>", methods=["DELETE"])
def delete_lahan(lahan_id):
    item = Lahan.query.get(lahan_id)
    if not item:
        return jsonify({"status": "fail", "message": "Data lahan tidak ditemukan"}), 404
    
    db.session.delete(item)
    db.session.commit()
    return jsonify(
        {"status": "success", "message": "Data lahan berhasil dihapus dari DB"}
    ), 200