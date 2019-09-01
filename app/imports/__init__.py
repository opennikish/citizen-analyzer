from . import import_controller


def init_app(app):
    app.register_blueprint(import_controller.bp)
