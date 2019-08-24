def test_dump():
    assert 1 == 1, "One not equals one"


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"hello" in response.data
