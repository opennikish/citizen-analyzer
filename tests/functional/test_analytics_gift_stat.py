import json
from . import utils


def test_return_valid_response(client):
    citizens = utils.read_files(['tests/functional/data/analytic/import_citizens.json'])
    citizens_json = json.loads(citizens[0])

    import_id = utils.import_citizens(client, citizens_json)
    url = '/imports/{}/citizens/birthdays'.format(import_id)

    response = client.get(url)

    assert response.status_code == 200

    response_json = json.loads(response.get_data(as_text=True))

    assert 'data' in response_json
    assert type(response_json['data']) is dict

    expected_response = json.loads(utils.read_files(['tests/functional/data/analytic/expected_gift_stat.json'])[0])

    _sort_by_citizen_id(response_json)
    _sort_by_citizen_id(expected_response)

    assert response_json['data'] == expected_response['data']


def test_not_found(client):
    non_existing_id = 123
    url = '/imports/{}/citizens/birthdays'.format(non_existing_id)
    response = client.get(url)

    assert response.status_code == 404


def _sort_by_citizen_id(response):
    for stat in response['data'].values():
        stat.sort(key=lambda x: x['citizen_id'])
