from psycopg2.extras import RealDictCursor, execute_values

from app import db

CREATE_IMPORT_TABLE_SQL = '''CREATE TABLE import_{id}
(
    id serial,
    citizen_id integer UNIQUE NOT NULL CHECK (citizen_id > 0),        
    town       VARCHAR(256) NOT NULL,
    street     VARCHAR(256) NOT NULL,
    building   VARCHAR(256) NOT NULL,
    apartment  integer NOT NULL CHECK (apartment > 0),
    name       VARCHAR(256) NOT NULL,
    birth_date VARCHAR(256) NOT NULL,
    gender     GENDER NOT NULL,
    
    CONSTRAINT import_{id}_pk PRIMARY KEY (id)
);'''

INSERT_CITIZENS_SQL = '''INSERT INTO {} (citizen_id, town, street, building, apartment, name, birth_date, gender) 
VALUES %s'''
INSERT_CITIZENS_MAPPER_TEMPLATE = '(%(citizen_id)s, %(town)s, %(street)s, %(building)s, %(apartment)s, %(name)s,' \
                                  ' %(birth_date)s, %(gender)s)'


def _generate_import_id(db_conn):
    # @todo: Check for exception: sql error, config error
    sql_generate_import_id = "SELECT nextval('import_prefix_seq')"

    with db_conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql_generate_import_id)
        res = cur.fetchone()
        return res['nextval']


def _create_import_table(db_conn, import_id):
    with db_conn.cursor() as cur:
        cur.execute(CREATE_IMPORT_TABLE_SQL.format(id=import_id))
    db_conn.commit()


def _bulk_upload_citizens(db_conn, to_upload, table_name):
    pass


def _bulk_upload_citizens(db_conn, citizens, bulk_size, import_id):
    _create_import_table(db_conn, import_id)
    table_name = "import_{}".format(import_id)
    with db_conn.cursor() as cursor:
        execute_values(cursor, INSERT_CITIZENS_SQL.format(table_name), citizens,
                       template=INSERT_CITIZENS_MAPPER_TEMPLATE, page_size=bulk_size)
    db_conn.commit()


def _bulk_upload_relatives(db_conn, relatives_cache, bulk_size):
    pass


def bulk_upload_citizens(citizens, relatives_cache, citizens_bulk_size, relatives_bulk_size):
    db_conn = db.pool.getconn()

    import_id = _generate_import_id(db_conn)
    _bulk_upload_citizens(db_conn, citizens, citizens_bulk_size, import_id)
    _bulk_upload_relatives(db_conn, relatives_cache, relatives_bulk_size)

    db.pool.putconn(db_conn)

    return import_id
