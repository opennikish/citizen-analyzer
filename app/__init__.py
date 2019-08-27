from flask import Flask, jsonify
from app import db, imports, middleware


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_pyfile("../config.py")
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    middleware.init_app(app)
    imports.init_app(app)

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': error.description}), 400

    @app.errorhandler(404)
    def bad_request(error):
        return jsonify({'error': error.description}), 404

    return app
