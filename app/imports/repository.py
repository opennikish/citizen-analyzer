from psycopg2.extras import RealDictCursor, execute_values

from app import db

CREATE_IMPORT_TABLE_SQL = '''CREATE TABLE import_{id}
(
    citizen_id integer UNIQUE NOT NULL PRIMARY KEY CHECK (citizen_id > 0),        
    town       VARCHAR(256) NOT NULL,
    street     VARCHAR(256) NOT NULL,
    building   VARCHAR(256) NOT NULL,
    apartment  integer NOT NULL CHECK (apartment > 0),
    name       VARCHAR(256) NOT NULL,
    birth_date VARCHAR(256) NOT NULL,
    gender     GENDER NOT NULL
);'''

CREATE_RELATIVES_TABLE_SQL = '''CREATE TABLE relatives_{id}
(
  citizen_id integer NOT NULL,
  relative_citizen_id integer NOT NULL,  
  
  PRIMARY KEY (citizen_id, relative_citizen_id),
  
  CONSTRAINT relatives_{id}_citizen_id_fkey FOREIGN KEY (citizen_id)
      REFERENCES import_{id} (citizen_id) MATCH SIMPLE
      ON UPDATE NO ACTION ON DELETE NO ACTION,

  CONSTRAINT relatives_{id}_relative_citizen_id_fkey FOREIGN KEY (relative_citizen_id)
      REFERENCES import_{id} (citizen_id) MATCH SIMPLE
      ON UPDATE NO ACTION ON DELETE NO ACTION    
);'''

INSERT_CITIZENS_SQL = '''INSERT INTO {} (citizen_id, town, street, building, apartment, name, birth_date, gender) 
VALUES %s'''

INSERT_CITIZENS_MAPPER_TEMPLATE = '(%(citizen_id)s, %(town)s, %(street)s, %(building)s, %(apartment)s, %(name)s,' \
                                  ' %(birth_date)s, %(gender)s)'

INSERT_RELATIVES_SQL = '''INSERT INTO {} (citizen_id, relative_citizen_id) VALUES %s'''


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


def _create_relatives_table(db_conn, import_id):
    with db_conn.cursor() as cur:
        cur.execute(CREATE_RELATIVES_TABLE_SQL.format(id=import_id))


def _bulk_upload_citizens(db_conn, citizens, bulk_size, import_id):
    _create_import_table(db_conn, import_id)
    table_name = "import_{}".format(import_id)
    with db_conn.cursor() as cursor:
        execute_values(cursor, INSERT_CITIZENS_SQL.format(table_name), citizens,
                       template=INSERT_CITIZENS_MAPPER_TEMPLATE, page_size=bulk_size)


def _bulk_upload_relatives(db_conn, citizens, bulk_size, import_id):
    _create_relatives_table(db_conn, import_id)

    to_upload = [[citizen['citizen_id'], rel_citizen_id] for citizen in citizens for rel_citizen_id in
                 citizen['relatives']]

    table_name = "relatives_{}".format(import_id)

    with db_conn.cursor() as cursor:
        execute_values(cursor, INSERT_RELATIVES_SQL.format(table_name), to_upload,
                       template=None, page_size=bulk_size)


def bulk_upload_citizens(citizens, citizens_bulk_size, relatives_bulk_size):
    db_conn = db.pool.getconn()

    import_id = _generate_import_id(db_conn)
    _bulk_upload_citizens(db_conn, citizens, citizens_bulk_size, import_id)
    _bulk_upload_relatives(db_conn, citizens, relatives_bulk_size, import_id)

    db_conn.commit()
    db.pool.putconn(db_conn)

    return import_id


def has_not_existing_citizens(citizen_ids, import_id, citizen_id):
    citizen_ids_params = ",".join(map(str, citizen_ids))
    # sql = "select array_agg(citizen_id) @> '{%s}' from relatives;"
    sql = "select array_agg(citizen_id) @> '{" + \
          citizen_ids_params + \
          "}' as bool from relatives_" + str(import_id) + ";"
    db_conn = db.pool.getconn()

    with db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(sql)
        res = cursor.fetchone()
        print(res)

    db.pool.putconn(db_conn)

    return res['bool']
