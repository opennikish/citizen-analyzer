from flask import g
from psycopg2.extras import RealDictCursor

from app.common.base_repository import BaseRepository
from .sql_statements import GET_CITIZEN_AGES_GROUP_BY_TOWN


class AnalyticRepository(BaseRepository):

    def get_citizen_ages_group_by_town(self, import_id):
        with g.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(GET_CITIZEN_AGES_GROUP_BY_TOWN.format(import_id=import_id))
            ages = cursor.fetchall()

        return ages
