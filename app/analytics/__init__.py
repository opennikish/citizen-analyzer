from . import analytic_controller, providers


def init_app(app):
    app.register_blueprint(analytic_controller.bp)


def get_providers():
    return providers.providers
