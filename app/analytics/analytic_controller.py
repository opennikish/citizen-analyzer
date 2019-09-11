from flask import Blueprint, jsonify
from werkzeug.exceptions import abort

from .analytic_service import AnalyticService

bp = Blueprint("analytic", __name__)


@bp.route("/imports/<int:import_id>/citizens/birthdays", methods=('GET',))
def get_gift_stat(import_id, analytic_service: AnalyticService):
    if import_id <= 0:
        abort(400, 'Bad identifiers')

    gift_stat = analytic_service.generate_gift_stat(import_id)

    return jsonify({'data': gift_stat}), 200


@bp.route("/imports/<int:import_id>/towns/stat/percentile/age", methods=('GET',))
def get_age_stat_by_cities(import_id, analytic_service: AnalyticService):
    res = analytic_service.get_citizen_ages_group_by_town(import_id)

    return jsonify({'data': list(res)}), 200
