from psycopg2.extras import RealDictCursor

from app import db


def _generate_import_id(db_conn):
    # @todo: Check for exception: sql error, config error
    sql_generate_import_id = "SELECT nextval('import_prefix_seq')"

    with db_conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql_generate_import_id)
        res = cur.fetchone()
        return res['nextval']


def bulk_upload_citizens(citizens, rel_cache):
    db_con = db.pool.getconn()

    import_id = _generate_import_id(db_con)

    db.pool.putconn(db_con)

    return import_id
