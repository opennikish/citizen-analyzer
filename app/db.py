import sys
import psycopg2
from psycopg2 import pool
import atexit

this = sys.modules[__name__]

this.pool = None


def db_close():
    if this.pool:
        print('Closing database connection pool..')
        this.pool.closeall()


def init_app(app):
    print("\nInitialize connection pool to DB..\n")
    this.pool = psycopg2.pool.SimpleConnectionPool(
        app.config['DB_MIN_CONN_COUNT'],
        app.config['DB_MAX_CONN_COUNT'],
        database=app.config['DB_NAME'],
        user=app.config['DB_USER'],
        password=app.config['DB_PASSWORD'],
        host=app.config['DB_HOST'],
        port=app.config['DB_PORT'])

    atexit.register(db_close)

    # @todo: fail-fast - check that import sequence exists
