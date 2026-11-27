import datetime

from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import Config

mongo_bp = Blueprint('mongo_logs', __name__, url_prefix='/api/v1/logs')

# Inisialisasi koneksi MongoDB dari konfigurasi terpusat
client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[Config.MONGO_DB_NAME]
log_collection = db['activity_logs']


# 1. READ ALL: Menampilkan maksimal 20 dokumen log aktivitas lahan terbaru
@mongo_bp.route('', methods=['GET'])
def get_all_logs():
    try:
        # Opsional: bisa filter log berdasarkan lahan_id (misal: ?lahan_id=LHN-01)
        lahan_id = request.args.get('lahan_id', '', type=str)
        query_filter = {"metadata.lahan_id": lahan_id} if lahan_id else {}

        logs = list(log_collection.find(query_filter).sort("timestamp", -1).limit(20))
        for log in logs:
            log['_id'] = str(log['_id'])  # Serialisasi BSON ObjectId ke String

        return jsonify({
            "status": "success",
            "total": len(logs),
            "data": logs
        }), 200
    except PyMongoError as e:
        return jsonify({"status": "error", "message": f"Gagal mengakses MongoDB: {e!s}"}), 500


# 2. READ ONE: Mengambil detail satu dokumen log berdasarkan ObjectId
@mongo_bp.route('/<string:log_id>', methods=['GET'])
def get_log_by_id(log_id):
    try:
        log = log_collection.find_one({"_id": ObjectId(log_id)})
        if not log:
            return jsonify({"status": "fail", "message": "Dokumen log aktivitas tidak ditemukan"}), 404
        log['_id'] = str(log['_id'])
        return jsonify({"status": "success", "data": log}), 200
    except InvalidId:
        return jsonify({"status": "fail", "message": "Format ObjectId tidak valid (harus 24 karakter hex)"}), 400


# 3. CREATE: Menyimpan log aktivitas pengelolaan lahan dengan embedded metadata dinamis
@mongo_bp.route('', methods=['POST'])
def create_log():
    data = request.get_json(silent=True)
    if not data or not data.get("action") or not data.get("user_id"):
        return jsonify({"status": "fail", "message": "Field 'action' dan 'user_id' wajib diisi"}), 400

    # Embedded Document metadata khusus konteks AgroManage (fleksibel sesuai jenis aksi)
    raw_meta = data.get("metadata", {})
    metadata_doc = {
        "lahan_id": raw_meta.get("lahan_id", "-"),
        "nama_lahan": raw_meta.get("nama_lahan", "-"),
        "detail": raw_meta.get("detail", {})
    }

    log_document = {
        "user_id": data["user_id"],      # Contoh: "admin" atau "petani_01"
        "action": data["action"],        # Contoh: "CREATE_LAHAN", "UPDATE_STATUS_TANAM", "DELETE_LAHAN"
        "metadata": metadata_doc,        # Embedded Document terstruktur namun tetap dinamis di field 'detail'
        "timestamp": datetime.datetime.now(datetime.UTC).isoformat()
    }

    try:
        result = log_collection.insert_one(log_document)
        log_document['_id'] = str(result.inserted_id)
        return jsonify({
            "status": "success",
            "message": "Log aktivitas lahan tersimpan di MongoDB",
            "data": log_document
        }), 201
    except PyMongoError as e:
        return jsonify({"status": "error", "message": f"Gagal menyimpan dokumen: {e!s}"}), 500


# 4. UPDATE: Memperbarui field tertentu pada dokumen log menggunakan operator $set
@mongo_bp.route('/<string:log_id>', methods=['PUT'])
def update_log(log_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"status": "fail", "message": "Request body JSON tidak boleh kosong"}), 400

    update_fields = {}
    if "action" in data:
        update_fields["action"] = data["action"]
    if "metadata" in data:
        update_fields["metadata"] = data["metadata"]

    if not update_fields:
        return jsonify({"status": "fail", "message": "Tidak ada field valid untuk diperbarui"}), 400

    update_fields["updated_at"] = datetime.datetime.now(datetime.UTC).isoformat()
    try:
        res = log_collection.update_one(
            {"_id": ObjectId(log_id)},
            {"$set": update_fields}
        )
        if res.matched_count == 0:
            return jsonify({"status": "fail", "message": "Dokumen log aktivitas tidak ditemukan"}), 404
        return jsonify({"status": "success", "message": "Dokumen log aktivitas berhasil diperbarui"}), 200
    except InvalidId:
        return jsonify({"status": "fail", "message": "Format ObjectId tidak valid"}), 400


# 5. DELETE: Menghapus dokumen log berdasarkan ObjectId
@mongo_bp.route('/<string:log_id>', methods=['DELETE'])
def delete_log(log_id):
    try:
        res = log_collection.delete_one({"_id": ObjectId(log_id)})
        if res.deleted_count == 0:
            return jsonify({"status": "fail", "message": "Dokumen log aktivitas tidak ditemukan"}), 404
        return jsonify({"status": "success", "message": "Dokumen log aktivitas berhasil dihapus"}), 200
    except InvalidId:
        return jsonify({"status": "fail", "message": "Format ObjectId tidak valid"}), 400