from flask import Flask, jsonify
from app import db, web, imports


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_pyfile("../config.py")
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    web.init_app(app)

    imports.init_app(app)

    return app
