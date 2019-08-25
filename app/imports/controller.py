from flask import Blueprint, jsonify, request
from werkzeug.exceptions import abort

from . import service

bp = Blueprint("imports", __name__)


@bp.route("/imports", methods=('POST',))
def handle_import():
    # `force=True` -- Flask will try to parse request body to JSON if no 'Content-Type: application/json' header.
    # In that case it's raises Bad Request for corrupted json, for example: { "foo": "bar }
    payload = request.get_json(force=True, cache=False)

    # Corner-Case: Flask's json module not raises the error for string like this: "{[]}" and returns it like a str
    if type(payload) == str:
        abort(400, 'Invalid JSON structure')

    if 'citizens' not in payload:
        abort(400, 'Invalid JSON structure')

    # Corner-case for: {"citizens": {}}
    if type(payload.get('citizens')) is not list:
        abort(400, 'Invalid JSON structure')

    import_id = service.import_citizens(payload.get('citizens'))

    return jsonify({'data': {'import_id': import_id}}), 201
