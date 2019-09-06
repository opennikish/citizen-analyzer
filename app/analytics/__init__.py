from . import analytic_controller


def init_app(app):
    app.register_blueprint(analytic_controller.bp)
