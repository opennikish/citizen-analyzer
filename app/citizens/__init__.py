from . import citizen_controller, providers


def init_app(app):
    app.register_blueprint(citizen_controller.bp)


def get_providers():
    return providers.providers
