import pytest
import os
from dotenv import load_dotenv

from app import create_app
from app import db

load_dotenv()

# @todo: Move to config
os.environ["FLASK_RUN_PORT"] = '8001'


@pytest.fixture(scope="session")
def app():
    app = create_app({"TESTING": True, "DB_NAME": os.getenv('FLASK_TEST_DB_NAME')})

    ctx = app.app_context()
    ctx.push()

    with app.app_context():
        db.init_db()

    yield app

    ctx.pop()


@pytest.fixture
def client(app):
    return app.test_client()
