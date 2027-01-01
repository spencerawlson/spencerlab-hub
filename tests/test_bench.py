"""Bench landing (approved Jan 1, 2027): pegboard + terminal, EN/FR, CAD prices."""
import pytest
from fastapi.testclient import TestClient

from app import main
from app.activity import Activity
from app.visitors import Visitors


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "CONTENT", tmp_path)
    monkeypatch.setattr(main, "ACTIVITY", Activity(tmp_path / "_data", tmp_path))
    monkeypatch.setattr(main, "VISITS", Visitors(tmp_path / "_data", "spencerlab.tech",
                                                 trusted_proxies={"testclient"}))
    monkeypatch.setenv("HUB_LAB_DISABLED", "1")
    with TestClient(main.app) as c:
        yield c


def test_bench_home_en(client):
    html = client.get("/").text
    assert "A server in your closet. A website that earns its keep." in html
    assert "Running on the bench right now" in html
    assert "$500–$1,500" in html and "$1,000–$5,000" in html
    assert "mailto:spencerawlson.spad@gmail.com" in html
    # interactive terminal preserved inside pegboard
    assert "data-console" in html and "data-console-input" in html
    assert html.index("pegboard") < html.index("data-console")


def test_bench_home_fr(client):
    html = client.get("/fr").text
    assert "Un serveur dans votre placard. Un site web qui rapporte." in html
    assert "500 $ à 1 500 $" in html and "1 000 $ à 5 000 $" in html
    assert "data-console-input" in html
