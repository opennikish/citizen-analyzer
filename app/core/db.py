import sys
import psycopg2
import atexit
import click
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

this = sys.modules[__name__]

this.pool = None

GET_ALL_IMPORTS_TABLE_SQL = '''SELECT table_name
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME LIKE 'import_%';'''

DROP_IMPORT_TABLE_SQL = '''DROP TABLE IF EXISTS {} CASCADE'''

GET_ALL_TABLES_SQL = '''SELECT table_name
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME LIKE '{}_%';'''

DROP_TABLE_SQL = '''DROP TABLE IF EXISTS {} CASCADE'''


def db_close():
    if this.pool:
        print('Closing database connection pool..')
        this.pool.closeall()


def _clear_tables(cursor, prefix):
    cursor.execute(GET_ALL_TABLES_SQL.format(prefix))
    import_tables = cursor.fetchall()
    for table in import_tables:
        print("Deleting {}...".format(table['table_name']))
        cursor.execute(DROP_TABLE_SQL.format(table['table_name']))


def init_db():
    db_conn = this.pool.getconn()

    with db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        _clear_tables(cursor, 'import')
        _clear_tables(cursor, 'relatives')

        cursor.execute(open("app/schema.sql", "r").read())
    db_conn.commit()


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

    @app.cli.command("init-db")
    def init_db_command():
        click.echo("Initializing database..")
        init_db()

    app.cli.add_command(init_db_command)

    # @todo: fail-fast - check that import sequence exists
