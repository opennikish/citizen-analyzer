from flask import g
from app import db


def init_app(app):
    @app.before_request
    def before_request():
        g.db_conn = db.pool.getconn()

    @app.after_request
    def after_request(response):
        # Fix for cyrillic (and other) characters
        response.headers.set('Content-Type', 'application/json; charset=utf-8')

        return response

    @app.teardown_request
    def teardown_request(response):
        db.pool.putconn(g.db_conn)
