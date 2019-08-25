from flask import Blueprint, jsonify, request

from . import service

bp = Blueprint("imports", __name__)


@bp.route("/imports", methods=('POST',))
def handle_import():
    # @todo: Check for 'Content-Type' header, if not set - parse JSON manually

    # @todo: Verify that it's not something wrong
    payload = request.get_json()

    import_id = service.import_citizens(payload.get('citizens'))

    return jsonify({'data': {'import_id': import_id}}), 201
