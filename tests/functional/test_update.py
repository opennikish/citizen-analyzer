import json
import pytest
from . import utils
from app import db

# If rows more then 1 - invalid relatives found
ENSURE_RELATIVES_SQL = '''SELECT * FROM relatives_{import_id} as r
    WHERE r.relative_citizen_id NOT IN (
        SELECT sub.citizen_id FROM relatives_{import_id} as sub
        WHERE sub.citizen_id = r.relative_citizen_id
        AND sub.relative_citizen_id = r.citizen_id
    )
limit 1;'''


def import_citizens(client):
    contents = utils.read_files(['tests/functional/data/update/import_citizens.json'])
    citizens_json = json.loads(contents[0])
    response = client.post("/imports", json=citizens_json)
    response_json = json.loads(response.get_data(as_text=True))

    return response_json['data']['import_id']


valid_citizens = utils.read_files([
    'tests/functional/data/update/valid_citizen_not_changed.json',
    'tests/functional/data/update/valid_citizen_main_fields_changed.json',
    'tests/functional/data/update/valid_citizen_relatives_changed.json',
    'tests/functional/data/update/valid_citizen_all_changed.json',
])


@pytest.mark.parametrize("valid_citizen", valid_citizens)
def test_valid_update(client, valid_citizen):
    valid_citizen_json = json.loads(valid_citizen)
    import_id = import_citizens(client)

    citizen_id = valid_citizen_json['data'].pop('citizen_id')

    url = '/imports/{}/citizens/{}'.format(import_id, citizen_id)
    response = client.patch(url, json=valid_citizen_json)

    response_json = json.loads(response.get_data(as_text=True))

    assert 'data' in response_json

    valid_citizen_json['data']['citizen_id'] = citizen_id
    assert len({k: v for k, v in response_json['data'].items() if v != valid_citizen_json['data'][k]}) == 0

    db_conn = db.pool.getconn()
    with db_conn.cursor() as cursor:
        cursor.execute(ENSURE_RELATIVES_SQL.format(import_id=import_id))
        assert cursor.rowcount == 0
