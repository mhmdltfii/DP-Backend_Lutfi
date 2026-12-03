from flask import Blueprint, request

from app.repositories.lahan_repo import LahanRepository
from app.utils.response_helper import error_response, fail_response, success_response

lahan_bp = Blueprint('lahan', __name__, url_prefix='/api/v1/lahan')
repo = LahanRepository()

from flask import Blueprint, request

from app.repositories.lahan_repo import LahanRepository
from app.utils.response_helper import fail_response, success_response

lahan_bp = Blueprint('lahan', __name__, url_prefix='/api/v1/lahan')
repo = LahanRepository()


@lahan_bp.route('', methods=['GET'])
def get_lahan():
    raw_page = request.args.get('page')
    raw_limit = request.args.get('limit')
    status = request.args.get('status')
    search = request.args.get('search')

    page = None
    limit = None

    if raw_page is not None:
        try:
            page = int(raw_page)
            if page <= 0:
                return fail_response("Parameter page harus berupa angka positif", code=400)
        except ValueError:
            return fail_response("Parameter page harus berupa angka valid", code=400)

    if raw_limit is not None:
        try:
            limit = int(raw_limit)
            if limit <= 0:
                return fail_response("Parameter limit harus berupa angka positif", code=400)
        except ValueError:
            return fail_response("Parameter limit harus berupa angka valid", code=400)

    lahan_list = repo.get_all(status=status, search=search, page=page, limit=limit)

    has_params = any([status, search, page, limit])
    if not lahan_list and has_params:
        return fail_response("Data lahan tidak ditemukan", code=404)

    data = [lahan.to_dict() for lahan in lahan_list]
    return success_response(
        data={"lahan": data, "total": len(data)},
        message="Berhasil mengambil data lahan"
    )


@lahan_bp.route('/<string:lahan_id>', methods=['GET'])
def get_lahan_by_id(lahan_id):
    lahan = repo.get_by_id(lahan_id)
    if not lahan:
        return fail_response("Data lahan tidak ditemukan", code=404)
    return success_response(data=lahan.to_dict())


@lahan_bp.route('', methods=['POST'])
def create_lahan():
    data = request.get_json() if request.is_json else None
    if not data or "namaLahan" not in data or "lokasi" not in data:
        return fail_response("namaLahan dan lokasi wajib diisi", code=400)

    try:
        new_lahan = repo.create(
            namaLahan=data["namaLahan"],
            lokasi=data["lokasi"],
            luas=data.get("luas", 0),
            jenisTanaman=data.get("jenisTanaman", "-"),
            tanggalTanam=data.get("tanggalTanam", "-"),
            statusLahan=data.get("statusLahan", "Status Bera")
        )

        return success_response(
            data=new_lahan.to_dict(),
            message="Data lahan berhasil ditambahkan",
            code=201
        )
    except Exception as e:
        return error_response(message=f"Gagal menyimpan data: {e!s}", code=500)