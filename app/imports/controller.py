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


def require_valid_payload(field_name, field_type):
    def decorator(api_handler):
        @wraps(api_handler)
        def check_payload(*args, **kwargs):
            payload = g.payload
            if type(payload) is not dict:
                abort(400, 'Invalid JSON structure')

            # Corner-case for: {"field_name": {}}
            if type(payload.get(field_name)) is not field_type:
                abort(400, 'Invalid JSON structure')

            return api_handler(*args, **kwargs)
        return check_payload
    return decorator


@bp.route("/imports", methods=('POST',))
@require_valid_json
@require_valid_payload('citizens', list)
def handle_import():
    payload = g.payload

    import_id = service.import_citizens(payload.get('citizens'))

    return jsonify({'data': {'import_id': import_id}}), 201


@bp.route("/imports/<int:import_id>/citizens/<int:citizen_id>", methods=('PATCH',))
@require_valid_json
@require_valid_payload('data', dict)
def handle_citizen_update(import_id, citizen_id):
    payload = g.payload

    if import_id <= 0 or citizen_id <= 0:
        abort(400, 'Bad identifiers')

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
