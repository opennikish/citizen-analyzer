from flask import Flask

from app import core, imports, citizens, analytics


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_pyfile("../config.py")
    if test_config is not None:
        app.config.update(test_config)

    core.init_app(app)
    imports.init_app(app)
    citizens.init_app(app)
    analytics.init_app(app)

    return app
