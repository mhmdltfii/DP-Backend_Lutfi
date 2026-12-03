from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import or_
from app.models.lahan_model import db, Lahan, Tanaman
from app.routes.auth_jwt_routes import role_required

advanced_lahan_bp = Blueprint('advanced_lahan_api', __name__, url_prefix='/api/v1/advanced/lahan')

# 1. READ: Paginasi dan Pencarian Dinamis (Filtering) Data Lahan
# Dapat diakses oleh semua role yang sudah login ('petani', 'mandor', 'user', maupun 'admin')
@advanced_lahan_bp.route('', methods=['GET'])
@jwt_required()
def get_paginated_lahan():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    search = request.args.get('search', '', type=str)
    status_filter = request.args.get('status', '', type=str)

    query = Lahan.query
    
    # Pencarian dinamis berdasarkan namaLahan, lokasi, atau jenisTanaman
    if search:
        query = query.filter(
            or_(
                Lahan.namaLahan.ilike(f"%{search}%"),
                Lahan.lokasi.ilike(f"%{search}%"),
                Lahan.jenisTanaman.ilike(f"%{search}%")
            )
        )
        
    # Filter opsional berdasarkan statusLahan
    if status_filter:
        query = query.filter(Lahan.statusLahan.ilike(f"%{status_filter}%"))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "status": "success",
        "data": [item.to_dict() for item in pagination.items],
        "pagination": {
            "current_page": pagination.page,
            "per_page": pagination.per_page,
            "total_pages": pagination.pages,
            "total_items": pagination.total
        }
    }), 200


# 2. CREATE: Transaksi Atomik Multi-Tabel (Lahan + Tanaman)
# Terproteksi khusus untuk role 'admin' (akan mengembalikan 403 Forbidden jika diakses non-admin)
@advanced_lahan_bp.route('/transaction-demo', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_lahan_with_tanaman_transaction():
    data = request.get_json(silent=True)
    if not data or not data.get("namaLahan") or not data.get("lokasi") or data.get("luas") is None:
        return jsonify({
            "status": "fail", 
            "message": "namaLahan, lokasi, dan luas wajib diisi"
        }), 400

    try:
        luas_val = int(data["luas"])
        if luas_val <= 0:
            return jsonify({"status": "fail", "message": "Luas lahan harus lebih besar dari 0"}), 400
    except (ValueError, TypeError):
        return jsonify({"status": "fail", "message": "Luas lahan harus berupa angka valid"}), 400

    try:
        # Generate ID Lahan otomatis (format LHN-XX) jika belum ada
        lahan_id = data.get("id")
        if not lahan_id:
            last_lahan = Lahan.query.order_by(Lahan.id.desc()).first()
            if last_lahan and last_lahan.id.startswith("LHN-"):
                try:
                    num = int(last_lahan.id.split("-")[1]) + 1
                except ValueError:
                    num = Lahan.query.count() + 1
            else:
                num = Lahan.query.count() + 1
            lahan_id = f"LHN-{num:02d}"

        # Langkah 1: Buat atau cari data Lahan
        lahan = Lahan.query.filter_by(namaLahan=data["namaLahan"].strip()).first()
        if not lahan:
            lahan = Lahan(
                id=lahan_id,
                namaLahan=data["namaLahan"].strip(),
                lokasi=data["lokasi"].strip(),
                luas=luas_val,
                jenisTanaman=data.get("jenisTanaman") or "-",
                tanggalTanam=data.get("tanggalTanam") or "-",
                statusLahan=data.get("statusLahan") or "Masa Tanam"
            )
            db.session.add(lahan)
            db.session.flush()  # Memperoleh lahan.id sebelum commit akhir

        # Langkah 2: Tambahkan entri Tanaman terkait ke tabel Tanaman (jika ada relasi model Tanaman)
        tanaman_baru = None
        if data.get("jenisTanaman") and data.get("jenisTanaman") != "-":
            tanaman_baru = Tanaman(
                nama_tanaman=data["jenisTanaman"].strip(),
                tanggal_tanam=data.get("tanggalTanam") or "-",
                status=data.get("statusLahan") or "Masa Tanam",
                lahan_id=lahan.id
            )
            db.session.add(tanaman_baru)

        db.session.commit()
        
        response_data = lahan.to_dict()
        if tanaman_baru and hasattr(tanaman_baru, 'to_dict'):
            response_data["detail_tanaman"] = tanaman_baru.to_dict()

        return jsonify({
            "status": "success",
            "message": "Transaksi lahan dan tanaman berhasil disimpan secara atomik",
            "data": response_data
        }), 201

    except (SQLAlchemyError, ValueError, TypeError) as e:
        db.session.rollback()
        return jsonify({
            "status": "error", 
            "message": f"Transaksi dibatalkan: {str(e)}"
        }), 500