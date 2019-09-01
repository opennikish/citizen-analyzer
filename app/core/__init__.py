from . import web
from . import db


def init_app(app):
    db.init_app(app)
    web.init_app(app)
