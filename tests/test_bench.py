"""Bench landing (approved Jan 1, 2027): pegboard + terminal, EN/FR, CAD prices.
Storefront trim (Spencer Jan 1 23:33): home keeps hero/services/process/bench/
FAQ/explore/closing only; telemetry/latest/building/videos/activity/topics
sections live on their own pages, not embedded in home."""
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
    assert "Build digital." in html
    assert "Running on the bench right now" in html
    assert "$500–$1,500" in html and "$1,000–$5,000" in html
    assert "mailto:spencerawlson.spad@gmail.com" in html
    # interactive terminal preserved inside pegboard
    assert "data-console" in html and "data-console-input" in html
    assert html.index("pegboard") < html.index("data-console")


def test_bench_home_fr(client):
    html = client.get("/fr").text
    assert "Construire le numérique." in html
    assert "500 $ à 1 500 $" in html and "1 000 $ à 5 000 $" in html
    assert "data-console-input" in html


def test_home_is_storefront_only(client):
    html = client.get("/").text
    # kept storefront pieces
    for keep in ("hero-net", "data-console", "console-data", "explore-strip",
                 "bench-closing", "Questions people ask first"):
        assert keep in html, keep
    # removed embedded sections (inner pages untouched)
    for gone in ('id="telemetry"', 'id="h-featured"', 'id="h-building"',
                 'id="h-recent"', 'id="h-videos"', 'id="h-activity"',
                 'id="h-topics"', "HA AGENTS", "Live lab telemetry",
                 "Now building", "contact-band"):
        assert gone not in html, gone
    # inner pages still discoverable from home
    for href in ('href="/posts"', 'href="/videos"', 'href="/topics"',
                 'href="/projects"', 'href="/lab"'):
        assert href in html, href


def test_home_storefront_fr(client):
    html = client.get("/fr").text
    assert "Explorer le labo" in html
    assert 'href="/fr/posts"' in html and 'href="/fr/lab"' in html
    assert 'id="telemetry"' not in html and "HA AGENTS" not in html
