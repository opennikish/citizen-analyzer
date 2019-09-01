from functools import wraps
from flask import Blueprint, jsonify, request, g
from werkzeug.exceptions import abort

from . import service

bp = Blueprint("imports", __name__)


class DecoratorError(RuntimeError):
    pass


def validate_json(field_name, field_type):
    """Validate that JSON from HTTP request body is not corrupted and contains the path like `{field_name: obj}`
    where `type(obj)` is `field_type`

    Not suitable for GET HTTP requests.

    :param field_name: the key name of the JSON.
    :param field_type: the key type of the JSON.
    :raises: :class:`DecoratorError` if it was applied to `GET` HTTP request handler
    """

    def decorator(api_handler):
        @wraps(api_handler)
        def check_payload(*args, **kwargs):
            if request.method == 'GET':
                raise DecoratorError('@validate_payload not suitable for GET requests')

            # `force=True` - Flask will try to parse request body to JSON if no 'Content-Type: application/json' header.
            # In that case it's raises Bad Request for corrupted json, for example: { "foo": "bar }
            payload = request.get_json(force=True)

            # Corner-Case: Flask's json module not raises the error for string like this: "{[]}" and returns it like a str
            if type(payload) == str:
                abort(400, 'Invalid JSON structure')

            if type(payload) is not dict:
                abort(400, 'Invalid JSON structure')

            # Corner-case for: {"field_name": {}}
            if type(payload.get(field_name)) is not field_type:
                abort(400, 'Invalid JSON structure')

            g.payload = payload

            return api_handler(*args, **kwargs)

        return check_payload

    return decorator


@bp.route("/imports", methods=('POST',))
@validate_json('citizens', list)
def handle_import():
    payload = g.payload

    import_id = service.import_citizens(payload.get('citizens'))

    return jsonify({'data': {'import_id': import_id}}), 201


@bp.route("/imports/<int:import_id>/citizens/<int:citizen_id>", methods=('PATCH',))
@validate_json('data', dict)
def handle_citizen_update(import_id, citizen_id):
    payload = g.payload

    if import_id <= 0 or citizen_id <= 0:
        abort(400, 'Bad identifiers')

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
