from psycopg2.extras import RealDictCursor, execute_values
from flask import g

from app.common.sql_statements import INSERT_RELATIVES_SQL
from app.common.base_repository import BaseRepository
from .sql_statements import CREATE_IMPORT_TABLE_SQL, CREATE_RELATIVES_TABLE_SQL, INSERT_CITIZENS_SQL, \
    INSERT_CITIZENS_MAPPER_TEMPLATE


class ImportRepository(BaseRepository):
    def _generate_import_id(self):
        # @todo: Check for exception: sql error, config error
        sql_generate_import_id = "SELECT nextval('import_prefix_seq')"

        with g.db_conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql_generate_import_id)
            res = cur.fetchone()
            return res['nextval']

    def _create_import_table(self, import_id):
        with g.db_conn.cursor() as cur:
            cur.execute(CREATE_IMPORT_TABLE_SQL.format(id=import_id))

    def _create_relatives_table(self, import_id):
        with g.db_conn.cursor() as cur:
            cur.execute(CREATE_RELATIVES_TABLE_SQL.format(id=import_id))

    def _bulk_upload_citizens(self, citizens, bulk_size, import_id):
        self._create_import_table(import_id)
        table_name = "import_{}".format(import_id)
        with g.db_conn.cursor() as cursor:
            execute_values(cursor, INSERT_CITIZENS_SQL.format(table_name), citizens,
                           template=INSERT_CITIZENS_MAPPER_TEMPLATE, page_size=bulk_size)

    def _bulk_upload_relatives(self, citizens, bulk_size, import_id):
        self._create_relatives_table(import_id)

        to_upload = [[citizen['citizen_id'], rel_citizen_id] for citizen in citizens for rel_citizen_id in
                     citizen['relatives']]

        with g.db_conn.cursor() as cursor:
            execute_values(cursor, INSERT_RELATIVES_SQL.format(import_id), to_upload, template=None,
                           page_size=bulk_size)

    def bulk_upload_citizens(self, citizens, citizens_bulk_size, relatives_bulk_size):
        import_id = self._generate_import_id()
        self._bulk_upload_citizens(citizens, citizens_bulk_size, import_id)
        self._bulk_upload_relatives(citizens, relatives_bulk_size, import_id)

        g.db_conn.commit()

        return import_id
