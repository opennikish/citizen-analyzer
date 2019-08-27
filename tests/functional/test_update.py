import json


# @todo: Tests for updating citizen:
# 1. Call import, save import_id to variable
# 2. Call citizen update (failed/success cases)

# If rows more then 1 - invalid relatives found
# SELECT * FROM relatives_9 as r
#     WHERE r.relative_citizen_id NOT IN (
#         SELECT sub.citizen_id FROM relatives_9 as sub
#         WHERE sub.citizen_id = r.relative_citizen_id
#         AND sub.relative_citizen_id = r.citizen_id
#     )
# limit 1;


def import_citizens(client):
    contents = _read_files(['tests/functional/data/import/valid_import.json'])
    citizens_json = json.loads(contents[0])
    response = client.post("/imports", json=citizens_json)
    response_json = json.loads(response.get_data(as_text=True))

    return response_json['data']['import_id']


def test_valid_update(client):
    import_id = import_citizens(client)


def _read_files(file_paths):
    contents = []

    for path in file_paths:
        with open(path, 'r') as f:
            contents.append(f.read())
    return contents
