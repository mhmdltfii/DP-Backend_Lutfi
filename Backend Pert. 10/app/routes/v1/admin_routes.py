from flask import Blueprint, jsonify, request

from app.repositories.lahan_repo import LahanRepository
from app.services.lahan_service import LahanService

admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/api/v1/admin/lahan"
)

repo = LahanRepository()
service = LahanService(repo)


@admin_bp.route('', methods=['GET'])
def get_all_lahan():
    try:
        lahan_list = service.fetch_all_lahan()

        data = [lahan.to_dict() for lahan in lahan_list]

        total_luas = sum(
            float(lahan.luas or 0)
            for lahan in lahan_list
        )

        lahan_siap_panen = 0
        lahan_siap_tanam = 0
        lahan_bera = 0

        for lahan in lahan_list:
            tanaman_list = lahan.tanaman_list

            if tanaman_list:
                status = tanaman_list[0].statusLahan

                if status == "Siap Panen":
                    lahan_siap_panen += 1

                elif status == "Pengolahan Tanah":
                    lahan_siap_tanam += 1

                elif status == "Status Bera":
                    lahan_bera += 1

        return jsonify({
            "status": "success",
            "message": "Berhasil mengambil seluruh data lahan",
            "data": {
                "lahan": data,
                "total": len(data),
                "statistik": {
                    "total_lahan": len(data),
                    "total_luas_m2": total_luas,
                    "lahan_siap_panen": lahan_siap_panen,
                    "lahan_siap_tanam": lahan_siap_tanam,
                    "lahan_bera": lahan_bera
                }
            }
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@admin_bp.route('/<string:lahan_id>', methods=['GET'])
def get_lahan_by_id(lahan_id):
    try:
        result, code = service.get_lahan_details(lahan_id)

        if code != 200:
            return jsonify(result), code

        result["data"] = result["data"].to_dict()

        return jsonify(result), code

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@admin_bp.route("", methods=["POST"])
def create_lahan():
    try:
        data = request.get_json(silent=True)

        result, code = service.add_new_lahan(data)

        if code == 201:
            result["data"] = result["data"].to_dict()

        return jsonify(result), code

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@admin_bp.route("/<string:lahan_id>", methods=["PUT"])
def update_lahan(lahan_id):
    try:
        data = request.get_json(silent=True)

        result, code = service.update_existing_lahan(
            lahan_id,
            data
        )

        if code == 200:
            result["data"] = result["data"].to_dict()

        return jsonify(result), code

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@admin_bp.route("/<string:lahan_id>", methods=["DELETE"])
def delete_lahan(lahan_id):
    try:
        result, code = service.delete_lahan_by_id(lahan_id)

        return jsonify(result), code

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500