from . import import_controller, providers


def init_app(app):
    app.register_blueprint(import_controller.bp)


def get_providers():
    return providers.providers
