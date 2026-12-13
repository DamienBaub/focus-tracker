def test_dashboard_page_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "No plan loaded yet" in r.text


def test_unknown_partial_is_404(client):
    assert client.get("/partials/nope").status_code == 404
