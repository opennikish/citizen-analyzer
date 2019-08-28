from psycopg2.extras import RealDictCursor, execute_values
from flask import g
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

INSERT_RELATIVES_SQL = '''INSERT INTO relatives_{} (citizen_id, relative_citizen_id) VALUES %s'''

GET_RELATIVE_IDS = '''SELECT relative_citizen_id FROM relatives_{import_id}
    WHERE citizen_id = {citizen_id};
'''

DELETE_RELATIVE_IDS = '''DELETE FROM relatives_{import_id}
WHERE (citizen_id = {citizen_id} AND relative_citizen_id IN %s )
OR (citizen_id IN %s AND relative_citizen_id={citizen_id});
'''

ADD_RELATIVES_SQL = '''INSERT INTO relatives_{import_id} VALUES %s
'''

GET_CITIZEN_SQL = '''SELECT * 
    FROM import_{import_id} as i
    WHERE i.citizen_id = {citizen_id}
    '''

GET_CITIZEN_SQL_WITH_RELATIVES = '''SELECT citizen_id, town, street, building, apartment, name, birth_date, gender,
    array(select relative_citizen_id from relatives_{import_id} as r where r.citizen_id = i.citizen_id) as relatives 
    FROM import_{import_id} as i
    WHERE i.citizen_id = {citizen_id}
    '''

GET_CITIZENS_SQL_WITH_RELATIVES = '''SELECT citizen_id, town, street, building, apartment, name, birth_date, gender,
    array(select relative_citizen_id from relatives_{import_id} as r where r.citizen_id = i.citizen_id) as relatives 
    FROM import_{import_id} as i;
    '''

IS_TABLE_EXISTS = '''
SELECT table_name
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME = '{}';
'''

UPDATE_CITIZEN_SQL = '''
UPDATE import_{import_id}
SET {updated_params_string}
WHERE citizen_id = {citizen_id} 
'''


def _generate_import_id():
    # @todo: Check for exception: sql error, config error
    sql_generate_import_id = "SELECT nextval('import_prefix_seq')"

    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql_generate_import_id)
        res = cur.fetchone()
        return res['nextval']


def _create_import_table(import_id):
    with g.db_conn.cursor() as cur:
        cur.execute(CREATE_IMPORT_TABLE_SQL.format(id=import_id))


def _create_relatives_table(import_id):
    with g.db_conn.cursor() as cur:
        cur.execute(CREATE_RELATIVES_TABLE_SQL.format(id=import_id))


def _bulk_upload_citizens(citizens, bulk_size, import_id):
    _create_import_table(import_id)
    table_name = "import_{}".format(import_id)
    with g.db_conn.cursor() as cursor:
        execute_values(cursor, INSERT_CITIZENS_SQL.format(table_name), citizens,
                       template=INSERT_CITIZENS_MAPPER_TEMPLATE, page_size=bulk_size)


def _bulk_upload_relatives(citizens, bulk_size, import_id):
    _create_relatives_table(import_id)

    to_upload = [[citizen['citizen_id'], rel_citizen_id] for citizen in citizens for rel_citizen_id in
                 citizen['relatives']]

    with g.db_conn.cursor() as cursor:
        execute_values(cursor, INSERT_RELATIVES_SQL.format(import_id), to_upload,
                       template=None, page_size=bulk_size)


def bulk_upload_citizens(citizens, citizens_bulk_size, relatives_bulk_size):
    g.db_conn = db.pool.getconn()

    import_id = _generate_import_id()
    _bulk_upload_citizens(citizens, citizens_bulk_size, import_id)
    _bulk_upload_relatives(citizens, relatives_bulk_size, import_id)

    g.db_conn.commit()

    return import_id


def has_not_existing_citizens(citizen_ids, import_id, citizen_id):
    citizen_ids_params = ",".join(map(str, citizen_ids))
    # sql = "select array_agg(citizen_id) @> '{%s}' from relatives;"
    sql = "select array_agg(citizen_id) @> '{" + \
          citizen_ids_params + \
          "}' as bool from import_" + str(import_id) + ";"

    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(sql)
        res = cursor.fetchone()
        print(res)

    return not res['bool']


def get_citizen_relatives(import_id, citizen_id):
    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(GET_RELATIVE_IDS.format(import_id=import_id, citizen_id=citizen_id))
        relative_ids = cursor.fetchall()

    return {value['relative_citizen_id'] for value in relative_ids}


def delete_citizen_relatives(import_id, citizen_id, to_delete_rel_ids):
    with g.db_conn.cursor() as cursor:
        cursor.execute(DELETE_RELATIVE_IDS.format(import_id=import_id, citizen_id=citizen_id),
                       tuple([to_delete_rel_ids, to_delete_rel_ids]))

    g.db_conn.commit()


def add_citizen_relatives(import_id, citizen_id, new_rels):
    with g.db_conn.cursor() as cursor:
        execute_values(cursor, INSERT_RELATIVES_SQL.format(import_id), new_rels, template=None, page_size=1000)

    g.db_conn.commit()


def get_citizen(import_id, citizen_id, with_relatives=False):
    sql = GET_CITIZEN_SQL_WITH_RELATIVES if with_relatives else GET_CITIZEN_SQL

    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(sql.format(import_id=import_id, citizen_id=citizen_id))
        citizen = cursor.fetchone()

    return citizen


def get_citizens(import_id):
    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(GET_CITIZENS_SQL_WITH_RELATIVES.format(import_id=import_id))
        citizens = cursor.fetchall()

    return citizens


def is_table_exists(import_table):
    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(IS_TABLE_EXISTS.format(import_table))
        res = cursor.fetchall()

    return len(res) > 0


def update_citizen(import_id, citizen_id, new_field_values):
    updated_params_string = ', '.join("{}='{}'".format(k, v) for k, v in new_field_values.items())

    sql = UPDATE_CITIZEN_SQL.format(import_id=import_id, citizen_id=citizen_id,
                                    updated_params_string=updated_params_string)

    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(sql)

    g.db_conn.commit()
