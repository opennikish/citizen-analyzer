from flask import Blueprint, g
from app import db

bp = Blueprint('middleware', __name__)


@bp.before_app_request
def before_app_request():
    g.db_conn = db.pool.getconn()


@bp.after_app_request
def after_app_request(response):
    # Fix for cyrillic (and other) characters
    response.headers.set('Content-Type', 'application/json; charset=utf-8')

    return response


@bp.teardown_app_request
def teardown_app_request(response):
    db.pool.putconn(g.db_conn)
