import json
import pytest
from . import utils
from app.core import db

ENSURE_RELATIVES_SQL = '''SELECT * FROM relatives_{import_id} as r
    WHERE r.relative_citizen_id NOT IN (
        SELECT sub.citizen_id FROM relatives_{import_id} as sub
        WHERE sub.citizen_id = r.relative_citizen_id
        AND sub.relative_citizen_id = r.citizen_id
    )
limit 1;'''

valid_citizens = utils.read_files([
    'tests/functional/data/update/valid_citizen_original.json',
    'tests/functional/data/update/valid_citizen_changed.json',
    'tests/functional/data/update/valid_citizen_fields_changed.json',
    'tests/functional/data/update/valid_citizen_relatives_changed.json',
    'tests/functional/data/update/valid_citizen_missed_fields.json',
    'tests/functional/data/update/valid_citizen_missed_fields_with_relatives.json',
])


@pytest.mark.parametrize("valid_citizen", valid_citizens)
def test_valid_update(client, valid_citizen):
    valid_citizen_json = json.loads(valid_citizen)
    import_id = utils.import_citizens(client)

    citizen_id = 1

    url = '/imports/{}/citizens/{}'.format(import_id, citizen_id)
    response = client.patch(url, json=valid_citizen_json)

    assert response.status_code == 200

    response_json = json.loads(response.get_data(as_text=True))

    assert 'data' in response_json

    expected_fields = {'citizen_id', 'town', 'street', 'building', 'apartment', 'name', 'birth_date', 'gender',
                       'relatives'}

    for k in response_json['data']:
        assert k in expected_fields

    valid_citizen_json['data']['citizen_id'] = citizen_id
    assert len({k: v for k, v in response_json['data'].items() if
                valid_citizen_json['data'].get(k) and v != valid_citizen_json['data'][k]}) == 0

    # Ensure that import has valid relatives
    _assert_relatives(import_id)


_invalid_json_strings = [
    '{}',
    '[]',
    '["data"]',
    '{"foo": {}}',
    '{"data": {}}',  # obj instead of arr
    '{"data": [{}]}',
    '{"data": [{}, {}, {}]}',
    '{"data": [{}, {}, {}]}',
]

invalid_citizens = utils.read_files([
    'tests/functional/data/update/invalid_citizen_changed.json',
    'tests/functional/data/update/invalid_citizen_fields_only.json',
    'tests/functional/data/update/invalid_citizen_relatives_only.json',
    'tests/functional/data/update/invalid_citizen_contains_id.json',
    'tests/functional/data/update/invalid_empty_data.json',
])

invalid_citizens.extend(_invalid_json_strings)


@pytest.mark.parametrize("invalid_citizen", invalid_citizens)
def test_invalid_update(client, invalid_citizen):
    invalid_citizen_json = json.loads(invalid_citizen)
    import_id = utils.import_citizens(client)

    citizen_id = 1

    url = '/imports/{}/citizens/{}'.format(import_id, citizen_id)
    response = client.patch(url, json=invalid_citizen_json)

    assert response.status_code == 400
    _assert_relatives(import_id)


def test_not_found(client):
    import_id = utils.import_citizens(client)
    citizen_str = utils.read_files(['tests/functional/data/update/valid_citizen_original.json'])[0]
    citizen = json.loads(citizen_str)
    citizen_id = 1404  # Non existing
    citizen['citizen_id'] = citizen_id

    url = '/imports/{}/citizens/{}'.format(import_id, citizen_id)
    response = client.patch(url, json=citizen)

    assert response.status_code == 404


def _assert_relatives(import_id):
    db_conn = db.pool.getconn()
    with db_conn.cursor() as cursor:
        cursor.execute(ENSURE_RELATIVES_SQL.format(import_id=import_id))

        # If rows more then 1 - invalid relatives found
        assert cursor.rowcount == 0
