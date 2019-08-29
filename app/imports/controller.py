from flask import Blueprint, jsonify, request, g
from werkzeug.exceptions import abort

from . import service
from functools import wraps

bp = Blueprint("imports", __name__)


def require_valid_json(api_handler):
    @wraps(api_handler)
    def check_json(*args, **kwargs):
        # `force=True` -- Flask will try to parse request body to JSON if no 'Content-Type: application/json' header.
        # In that case it's raises Bad Request for corrupted json, for example: { "foo": "bar }
        payload = request.get_json(force=True, cache=False)

        # Corner-Case: Flask's json module not raises the error for string like this: "{[]}" and returns it like a str
        if type(payload) == str:
            abort(400, 'Invalid JSON structure')

        g.payload = payload

        return api_handler(*args, **kwargs)

    return check_json


@bp.route("/imports", methods=('POST',))
@require_valid_json
def handle_import():
    payload = g.payload

    if 'citizens' not in payload:
        abort(400, 'Invalid JSON structure')

    # Corner-case for: {"citizens": {}}
    if type(payload.get('citizens')) is not list:
        abort(400, 'Invalid JSON structure')

    import_id = service.import_citizens(payload.get('citizens'))

    return jsonify({'data': {'import_id': import_id}}), 201


@bp.route("/imports/<int:import_id>/citizens/<int:citizen_id>", methods=('PATCH',))
@require_valid_json
def handle_citizen_update(import_id, citizen_id):
    if import_id <= 0 or citizen_id <= 0:
        abort(400, 'Bad identifiers')

    payload = g.payload

    if type(payload.get('data')) is not dict:
        abort(400, 'Invalid JSON structure')

    # Corner-case for: {"data": {}}
    if len(payload.get('data')) < 1:
        abort(400, 'Invalid JSON structure')

    if payload.get('data').get('citizen_id'):
        abort(400, 'Invalid JSON structure')

    _citizen = service.update_citizen(payload['data'], import_id, citizen_id)

    return jsonify({'data': _citizen}), 200


@bp.route("/imports/<int:import_id>/citizens", methods=('GET',))
def handle_get_citizens(import_id):
    if import_id <= 0:
        abort(400, 'Bad identifier')

    citizens = service.get_citizens(import_id)

    return jsonify({'data': citizens}), 200
