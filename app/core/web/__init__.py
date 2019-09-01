from .middlewares import bp as middlewares_bp
from .error_handlers import bp as error_handlers_bp


def init_app(app):
    app.register_blueprint(middlewares_bp)
    app.register_blueprint(error_handlers_bp)
