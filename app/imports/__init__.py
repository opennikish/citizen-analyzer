from . import controller


def init_app(app):
    app.register_blueprint(controller.bp)
