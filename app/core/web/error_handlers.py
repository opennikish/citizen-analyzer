from flask import Blueprint, jsonify

bp = Blueprint('error_handler', __name__)


@bp.app_errorhandler(400)
def bad_request(error):
    return jsonify({'error': error.description}), 400


@bp.app_errorhandler(404)
def bad_request(error):
    return jsonify({'error': error.description}), 404
