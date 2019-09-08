from flask import Flask
from flask_injector import FlaskInjector

from app import core, imports, citizens, analytics


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_pyfile("../config.py")
    if test_config is not None:
        app.config.update(test_config)

    core.init_app(app)

    features = [imports, citizens, analytics]
    providers = []

    for feature in features:
        feature.init_app(app)
        providers.extend(feature.get_providers())

    FlaskInjector(app=app, modules=providers)

    return app
