from flask import Blueprint, jsonify, g
from werkzeug.exceptions import abort

from app.core.web.decorators import validate_json
from .citizen_service import CitizenService

bp = Blueprint("citizens", __name__)


@bp.route("/imports/<int:import_id>/citizens/<int:citizen_id>", methods=('PATCH',))
@validate_json('data', dict)
def handle_citizen_update(import_id, citizen_id, citizen_service: CitizenService):
    payload = g.payload

    if import_id <= 0 or citizen_id <= 0:
        abort(400, 'Bad identifiers')

    if len(payload.get('data')) < 1:
        abort(400, 'Invalid JSON structure')

    if payload.get('data').get('citizen_id'):
        abort(400, 'Invalid JSON structure')

    _citizen = citizen_service.update_citizen(payload['data'], import_id, citizen_id)

    return jsonify({'data': _citizen}), 200


@bp.route("/imports/<int:import_id>/citizens", methods=('GET',))
def handle_get_citizens(import_id, citizen_service: CitizenService):
    if import_id <= 0:
        abort(400, 'Bad identifier')

    citizens = citizen_service.get_citizens(import_id)

    return jsonify({'data': citizens}), 200
