import json

import pytest
from psycopg2.extras import RealDictCursor

from app import db


# @todo: Move helpers to separate module
# @todo: !! Check missed fields

def _make_valid_json_strings():
    _valid_json_strings = [
        '{"citizens": []}',
    ]

    _valid_json_strings.extend(_read_files([
        'tests/functional/data/import/valid_import.json',
        'tests/functional/data/import/valid_import2.json'
    ]))

    return _valid_json_strings


def _make_corrupted_json_strings():
    _corrupted_json_strings = [
        '{[]}',
        'Not a JSON',
        '',
        '{ ... }',
        '{ "foo": "bar }'  # No closing bracket
        '{"citizens": []'  # No closing bracket
    ]

    _corrupted_json_strings.extend(_read_files([
        'tests/functional/data/import/import_corrupted_json_lost_bracket.json',
        'tests/functional/data/import/import_corrupted_json_truncated.json'
    ]))

    return _corrupted_json_strings


def _make_invalid_json_strings():
    _invalid_json_strings = [
        '{}',
        '[]',
        '{"foo": {}}',
        '{"citizens": {}}',  # obj instead of arr
        '{"citizens": [{}]}',
        '{"citizens": [{}, {}, {}]}',
        '{"citizens": [{}, {}, {}]}',
    ]

    _invalid_json_strings.extend(_read_files([
        'tests/functional/data/import/invalid_import_missed_fields.json',
        'tests/functional/data/import/invalid_import_extra_fields.json',
        'tests/functional/data/import/import_invalid_relatives.json',
        'tests/functional/data/import/import_invalid_domain_validation.json',
        'tests/functional/data/import/invalid_import_non_uniq_citizens.json',
    ]))

    return _invalid_json_strings


def _read_files(file_paths):
    contents = []

    for path in file_paths:
        with open(path, 'r') as f:
            contents.append(f.read())
    return contents


valid_json_strings = _make_valid_json_strings()
invalid_json_strings = _make_invalid_json_strings()
corrupted_json_strings = _make_corrupted_json_strings()


@pytest.mark.parametrize("valid_json_string", valid_json_strings)
def test_valid_import_with_json_object(client, valid_json_string):
    citizens_json = json.loads(valid_json_string)
    response = client.post("/imports", json=citizens_json)
    _verify_valid_import(response, valid_json_string)


@pytest.mark.parametrize("valid_json_string", valid_json_strings)
def test_valid_import__with_json_string(client, valid_json_string):
    response = client.post("/imports", data=valid_json_string)
    _verify_valid_import(response, valid_json_string)


def _verify_valid_import(response, valid_json_string):
    assert response.status_code == 201

    response_json = json.loads(response.get_data(as_text=True))
    assert 'data' in response_json
    assert 'import_id' in response_json['data']

    import_id = response_json['data']['import_id']

    citizens_json = json.loads(valid_json_string)

    db_conn = db.pool.getconn()
    with db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("select count(*) from import_{}".format(import_id))
        count = cursor.fetchone()['count']
        assert count == len(citizens_json['citizens']), "Imported citizens length is different then uploaded"

    expected_relatives_count = 0
    for citizen in citizens_json['citizens']:
        expected_relatives_count += len(citizen['relatives'])

    with db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("select count(*) from relatives_{}".format(import_id))
        count = cursor.fetchone()['count']
        assert count == expected_relatives_count, "Invalid relative count inserted"

    db.pool.putconn(db_conn)


@pytest.mark.parametrize("invalid_json_string", invalid_json_strings)
def test_invalid_import(client, invalid_json_string):
    citizens_json = json.loads(invalid_json_string)

    response = client.post("/imports", json=citizens_json)

    assert response.status_code == 400, "Error with: {}".format(invalid_json_string)


@pytest.mark.parametrize("corrupted_json_string", corrupted_json_strings)
def test_corrupted_import(client, corrupted_json_string):
    response = client.post("/imports", data=corrupted_json_string)
    assert response.status_code == 400, "Error with: {}".format(corrupted_json_strings)
