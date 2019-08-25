def test_dumb():
    assert 1 == 1, "One not equals one"


def test_index(client):
    response = client.get("/")
    assert response.status_code == 404
