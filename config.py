from dotenv import load_dotenv
import os

load_dotenv()

FLASK_APP = os.getenv('FLASK_APP')
ENV = os.getenv('FLASK_ENV')
DEBUG = os.getenv('FLASK_DEBUG')
RUN_PORT = os.getenv('FLASK_RUN_PORT')
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DB_NAME = os.getenv('FLASK_DB_NAME')
DB_USER = os.getenv('FLASK_DB_USER')
DB_PASSWORD = os.getenv('FLASK_DB_PASSWORD')
DB_HOST = os.getenv('FLASK_DB_HOST')
DB_PORT = os.getenv('FLASK_DB_PORT')
DB_MIN_CONN_COUNT = os.getenv('APP_DB_MIN_CONN_COUNT')
DB_MAX_CONN_COUNT = os.getenv('APP_DB_MAX_CONN_COUNT')

IMPORT_BULK_CITIZEN_COUNT = int(os.getenv('APP_IMPORT_BULK_CITIZEN_COUNT'))
IMPORT_BULK_RELATIVES_COUNT = int(os.getenv('APP_IMPORT_BULK_RELATIVES_COUNT'))

# UTF-8 support
JSON_AS_ASCII = False

AGE_PERCENTILES = [50, 75, 99]
