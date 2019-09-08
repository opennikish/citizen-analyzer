from flask import g
from psycopg2.extras import RealDictCursor

from .sql_statements import IS_TABLE_EXISTS, GET_CITIZENS_WITHOUT_RELATIVES, GET_CITIZENS_SQL_WITH_RELATIVES, \
    GET_RELATIVE_IDS, GET_RELATIVE_IDS_ALL


class BaseRepository:
    def is_table_exists(self, import_table):
        with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(IS_TABLE_EXISTS.format(import_table))
            res = cursor.fetchall()

        return len(res) > 0

    def get_citizens(self, import_id, fields=None, with_relatives=True):
        _fields = ', '.join(fields) if fields else '*'

        sql = GET_CITIZENS_SQL_WITH_RELATIVES if with_relatives else GET_CITIZENS_WITHOUT_RELATIVES
        sql = sql.format(fields=_fields, import_id=import_id)

        with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql)
            citizens = cursor.fetchall()

        return citizens

    def get_citizen_relatives(self, import_id, citizen_id):
        with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(GET_RELATIVE_IDS.format(import_id=import_id, citizen_id=citizen_id))
            relative_ids = cursor.fetchall()

        return {value['relative_citizen_id'] for value in relative_ids}

    def get_relatives(self, import_id):
        with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(GET_RELATIVE_IDS_ALL.format(import_id=import_id))
            relative_ids = cursor.fetchall()

        return relative_ids
