from flask import g
from app import db


def init_app(app):
    @app.before_request
    def before_request():
        g.db_conn = db.pool.getconn()

    @app.after_request
    def after_request(response):
        # if g.db_conn:
        db.pool.putconn(g.db_conn)
        return response
