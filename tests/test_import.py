import json

with open('tests/data/valid_import.json', 'r') as f:
    valid_import = f.read()


def test_index(client):
    # response = client.post("/imports", json=json.loads(valid_import), content_type='application/json')
    response = client.post("/imports", json=json.loads(valid_import))

    assert response.status_code == 201
    response_json = json.loads(response.get_data(as_text=True))
    assert 'data' in response_json
    assert 'import_id' in response_json['data']
