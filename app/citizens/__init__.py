from . import citizen_controller


def init_app(app):
    app.register_blueprint(citizen_controller.bp)
