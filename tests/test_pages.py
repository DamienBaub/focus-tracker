import pytest


def test_dashboard_page_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "No plan loaded yet" in r.text


def test_unknown_partial_is_404(client):
    assert client.get("/partials/nope").status_code == 404


@pytest.mark.parametrize(
    ("path", "marker"),
    [
        ("/focus", 'id="timer-button"'),
        ("/learning", 'id="tasks"'),
        ("/wellbeing", "Wellbeing"),
        ("/assistant", 'id="chat-form"'),
    ],
)
def test_each_feature_has_its_own_page(client, path, marker):
    r = client.get(path)
    assert r.status_code == 200
    assert marker in r.text
    assert f'href="{path}" class="active"' in r.text
