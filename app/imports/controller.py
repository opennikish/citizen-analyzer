from flask import Blueprint, jsonify, request, g
from werkzeug.exceptions import abort

from app.web.decorators import validate_json

from . import service

bp = Blueprint("imports", __name__)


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
