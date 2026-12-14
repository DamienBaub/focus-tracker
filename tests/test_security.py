def test_blocks_post_from_another_website(client):
    response = client.post(
        "/tasks",
        data={"title": "Evil", "est_minutes": 30},
        headers={"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site"},
    )
    assert response.status_code == 403


def test_allows_post_from_the_app_itself(client):
    response = client.post(
        "/tasks",
        data={"title": "Mine", "est_minutes": 30},
        headers={"Origin": "http://127.0.0.1", "Sec-Fetch-Site": "same-origin"},
    )
    assert response.status_code == 200


def test_rejects_unknown_host(client):
    assert client.get("/", headers={"Host": "evil.example"}).status_code == 400
