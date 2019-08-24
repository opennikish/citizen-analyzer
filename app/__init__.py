from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_pyfile("../config.py")
    if test_config is not None:
        app.config.update(test_config)

    @app.route("/")
    def hello():
        return "hello"

    return app
