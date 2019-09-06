from flask import g
from psycopg2.extras import RealDictCursor, execute_values

from app.common.sql_statements import INSERT_RELATIVES_SQL, GET_CITIZENS_SQL_WITH_RELATIVES
from .sql_statements import GET_RELATIVE_IDS, DELETE_RELATIVE_IDS, GET_CITIZEN_SQL, \
    GET_CITIZEN_SQL_WITH_RELATIVES, UPDATE_CITIZEN_SQL
from ..common.base_service import get_citizens as _get_citizens
from ..common.sql_statements import IS_TABLE_EXISTS


def has_not_existing_citizens(citizen_ids, import_id, citizen_id):
    citizen_ids_params = ",".join(map(str, citizen_ids))

    # example: select array_agg(citizen_id) @> '{1, 2, 3}' from relatives_{id};"
    sql = "select array_agg(citizen_id) @> '{" + \
          citizen_ids_params + \
          "}' as bool from import_" + str(import_id) + ";"

    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(sql)
        res = cursor.fetchone()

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


# !!
def get_citizens(import_id):
    with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(GET_CITIZENS_SQL_WITH_RELATIVES.format(import_id=import_id))
        citizens = cursor.fetchall()

    return citizens


# def get_citizens(import_id):
# with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
#     cursor.execute(GET_CITIZENS_SQL_WITH_RELATIVES.format(import_id=import_id))
#     citizens = cursor.fetchall()
#
# return citizens


# def get_citizens(import_id, fields=None, with_relatives=True):
#     _fields = ', '.join(fields) if fields else '*'
#
#     sql = GET_CITIZENS_SQL_WITH_RELATIVES if with_relatives else GET_CITIZENS_WITHOUT_RELATIVES
#     sql = sql.format(fields=_fields, import_id=import_id)
#
#     with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
#         cursor.execute(sql)
#         citizens = cursor.fetchall()
#
#     return citizens
def get_citizens(import_id, fields=None, with_relatives=True):
    return _get_citizens(import_id, fields, with_relatives)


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
