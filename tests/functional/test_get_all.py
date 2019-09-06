import json
from . import utils


def test_return_valid_response(client):
    expected_citizens = utils.read_files(['tests/functional/data/update/import_citizens.json'])
    expected_citizens_json = json.loads(expected_citizens[0])

    import_id = utils.import_citizens(client, expected_citizens_json)
    url = '/imports/{}/citizens'.format(import_id)

    response = client.get(url)

    assert response.status_code == 200

    response_json = json.loads(response.get_data(as_text=True))

    assert 'data' in response_json
    assert type(response_json['data']) is list
    assert len(response_json['data']) == len(expected_citizens_json['citizens'])

    print('=================')
    print(response_json['data'][0].keys())
    print('-------------')
    print(expected_citizens_json['citizens'][0])
    print('=================')

    assert response_json['data'] == expected_citizens_json['citizens']


def test_not_found(client):
    non_existing_id = 123
    url = '/imports/{}/citizens'.format(non_existing_id)
    response = client.get(url)

    assert response.status_code == 404
