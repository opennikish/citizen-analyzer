from flask import Blueprint, jsonify, request

from . import service

bp = Blueprint("imports", __name__)


@bp.route("/imports", methods=('POST',))
def handle_import():
    # @todo: Check for 'Content-Type' header, if not set - parse JSON manually
    import_id = service.import_citizens(request.json)

    return jsonify({'import_id': import_id})
