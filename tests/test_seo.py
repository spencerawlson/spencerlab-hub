import json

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


@pytest.mark.parametrize("path", ["/", "/projects", "/services", "/creation-site-web-haiti",
                                  "/about", "/topics", "/lab", "/posts"])
def test_pages_have_seo_head(client, path):
    r = client.get(path)
    assert r.status_code == 200
    html = r.text
    assert '<link rel="canonical" href="https://spencerlab.tech' in html
    assert 'property="og:title"' in html and 'name="twitter:card"' in html
    assert 'hreflang="fr"' in html
    # JSON-LD parses and names the service areas
    start = html.index('application/ld+json">') + len('application/ld+json">')
    data = json.loads(html[start:html.index("</script>", start)])
    biz = data["@graph"][0]
    assert biz["@type"] == "ProfessionalService"
    assert {a["name"] for a in biz["areaServed"]} >= {"Montréal", "Haiti"}


def test_haiti_landing_is_french(client):
    html = client.get("/creation-site-web-haiti").text
    assert '<html lang="fr">' in html
    assert "Création de site web" in html and "1 000 $ CAD" in html
    assert '"@type":"FAQPage"' in html


def test_sitemap_and_robots(client):
    sm = client.get("/sitemap.xml").text
    assert "/creation-site-web-haiti" in sm and "/services" in sm
    robots = client.get("/robots.txt").text
    assert "Sitemap: https://spencerlab.tech/sitemap.xml" in robots


def test_search_noindex(client):
    assert 'name="robots" content="noindex,follow"' in client.get("/search").text
