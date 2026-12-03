from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app.schemas.user_schema import UserLahanRegisterSchema, UserLahanLoginSchema

val_bp = Blueprint('validation_demo', __name__, url_prefix='/api/v1/auth-val')
register_schema = UserLahanRegisterSchema()
login_schema = UserLahanLoginSchema()


@val_bp.route('/register', methods=['POST'])
def register_agromanage_user():
    # 1. Validasi Header Content-Type & sintaksis JSON secara aman
    if not request.is_json:
        return jsonify({
            "status": "fail",
            "message": "Header Content-Type wajib application/json"
        }), 400

    raw_payload = request.get_json(silent=True)
    if raw_payload is None:
        return jsonify({
            "status": "fail",
            "message": "Sintaksis JSON pada request body rusak atau kosong"
        }), 400

    # 2. Validasi Skema Deklaratif menggunakan Marshmallow
    try:
        validated_data = register_schema.load(raw_payload)
        # Serialisasi kembali agar field load_only (password) otomatis disembunyikan
        safe_response_data = register_schema.dump(validated_data)
        return jsonify({
            "status": "success",
            "message": "Data pengguna AgroManage valid dan siap diproses",
            "data": safe_response_data
        }), 201
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi data registrasi AgroManage gagal",
            "errors": err.messages
        }), 422


@val_bp.route('/login', methods=['POST'])
def login_agromanage_user():
    if not request.is_json:
        return jsonify({
            "status": "fail",
            "message": "Header Content-Type wajib application/json"
        }), 400

    raw_payload = request.get_json(silent=True)
    if raw_payload is None:
        return jsonify({
            "status": "fail",
            "message": "Sintaksis JSON pada request body rusak atau kosong"
        }), 400

    try:
        validated_data = login_schema.load(raw_payload)
        safe_response_data = login_schema.dump(validated_data)
        return jsonify({
            "status": "success",
            "message": "Format kredensial login AgroManage valid",
            "data": safe_response_data
        }), 200
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi data login AgroManage gagal",
            "errors": err.messages
        }), 422


@val_bp.route('/trigger-500-demo', methods=['GET'])
def trigger_internal_server_error_demo():
    # Simulasi bug kalkulasi luas/kuota lahan untuk menguji global error handler 500
    hasil = 100 / 0
    return jsonify({"hasil": hasil}), 200