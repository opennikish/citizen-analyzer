import json


def read_files(file_paths):
    contents = []

    for path in file_paths:
        with open(path, 'r') as f:
            contents.append(f.read())
    return contents


def import_citizens(client, citizens_json=None):
    # citizens_string = prepared or read_files(['tests/functional/data/update/import_citizens.json'])[0]
    if not citizens_json:
        citizens_string = read_files(['tests/functional/data/update/import_citizens.json'])[0]
        citizens_json = json.loads(citizens_string)

    response = client.post("/imports", json=citizens_json)
    response_json = json.loads(response.get_data(as_text=True))

    return response_json['data']['import_id']
