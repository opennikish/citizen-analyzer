from flask import Flask
from app import db


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_pyfile("../config.py")
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)

    @app.route("/")
    def hello():
        return "hello"

    return app
