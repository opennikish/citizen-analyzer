from flask import Blueprint, jsonify, g
from werkzeug.exceptions import abort

from . import analytic_service

bp = Blueprint("analytic_", __name__)


@bp.route("/imports/<int:import_id>/citizens/birthdays", methods=('GET',))
def handle_citizen_update(import_id):
    if import_id <= 0:
        abort(400, 'Bad identifiers')

    citizens = analytic_service.get_citizens(import_id, fields=['citizen_id, birth_date'], with_relatives=False)
    # citizens = analytic_service.get(import_id, fields=['citizen_id, birth_date'], with_relatives=False)

    # current_relative_ids = citizen_repository.get_citizen_relatives(import_id, citizen_id)

    # - [x] Take citizen_id, birthday from imports - put to list
    # - [ ] Take relatives - put to hm: {citizen_id: { relatives: [], birthday: '01.01.2019' }}
    # - [ ] Walk through array - put dates into hm
    # - [ ] Walk through hm - collect all info on the fly

    return jsonify({'data': citizens}), 200
