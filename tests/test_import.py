import json
from psycopg2.extras import RealDictCursor

from app import db

with open('tests/data/valid_import.json', 'r') as f:
    valid_import = f.read()


def test_valid_import(client):
    # response = client.post("/imports", json=json.loads(valid_import), content_type='application/json')
    citizens_json = json.loads(valid_import)
    response = client.post("/imports", json=citizens_json)

    assert response.status_code == 201
    response_json = json.loads(response.get_data(as_text=True))
    assert 'data' in response_json
    assert 'import_id' in response_json['data']

    import_id = response_json['data']['import_id']

    db_conn = db.pool.getconn()
    with db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("select count(*) from import_{}".format(import_id))
        count = cursor.fetchone()['count']
        assert count == len(citizens_json['citizens'])

    expected_relatives_count = 0
    for citizen in citizens_json['citizens']:
        expected_relatives_count += len(citizen['relatives'])

    with db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("select count(*) from relatives_{}".format(import_id))
        count = cursor.fetchone()['count']
        assert count == expected_relatives_count

    db.pool.putconn(db_conn)
