from flask import Blueprint, jsonify
from werkzeug.exceptions import abort

from .analytic_service import AnalyticService 

bp = Blueprint("analytic_", __name__)


@bp.route("/imports/<int:import_id>/citizens/birthdays", methods=('GET',))
def handle_citizen_update(import_id, analytic_service: AnalyticService):
    if import_id <= 0:
        abort(400, 'Bad identifiers')

    citizens = analytic_service.get_citizens(import_id, fields=['citizen_id, birth_date'], with_relatives=False)
    relatives = analytic_service.get_relatives_hm(import_id)

    # current_relative_ids = citizen_repository.get_citizen_relatives(import_id, citizen_id)

    # - [x] Take citizen_id, birthday from imports - put to list
    # - [x] Take relatives - put to hm: {citizen_id: { relatives: [], birthday: '01.01.2019' }}
    # - [ ] Walk through array - put dates into hm
    # - [ ] Walk through hm - collect all info on the fly

    # return jsonify({'data': citizens}), 200
    return jsonify({'data': relatives}), 200
