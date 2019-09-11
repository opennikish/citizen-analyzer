from flask import Blueprint, jsonify
from werkzeug.exceptions import abort

from .analytic_service import AnalyticService

bp = Blueprint("analytic", __name__)

AGE_PERCENTILES = [50, 75, 99]


@bp.route("/imports/<int:import_id>/citizens/birthdays", methods=('GET',))
def get_gift_stat(import_id, analytic_service: AnalyticService):
    if import_id <= 0:
        abort(400, 'Bad identifiers')

    gift_stat = analytic_service.generate_gift_stat(import_id)

    return jsonify({'data': gift_stat}), 200


@bp.route("/imports/<int:import_id>/towns/stat/percentile/age", methods=('GET',))
def get_age_stat_by_towns(import_id, analytic_service: AnalyticService):
    if import_id <= 0:
        abort(400, 'Bad identifiers')

    res = analytic_service.get_age_stat_by_towns(import_id, AGE_PERCENTILES)

    return jsonify({'data': res}), 200
