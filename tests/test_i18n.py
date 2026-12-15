"""Bilingual site: French under /fr, English at the root, light theme only."""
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


@pytest.mark.parametrize("en,fr", [
    ("/", "/fr"), ("/services", "/fr/services"), ("/projects", "/fr/projects"),
    ("/about", "/fr/about"), ("/posts", "/fr/posts"), ("/topics", "/fr/topics"),
    ("/lab", "/fr/lab"), ("/videos", "/fr/videos"),
])
def test_en_fr_pairs(client, en, fr):
    r_en, r_fr = client.get(en), client.get(fr)
    assert r_en.status_code == r_fr.status_code == 200
    assert '<html lang="en">' in r_en.text and '<html lang="fr">' in r_fr.text
    # hreflang pair + x-default=en on both, canonical is self
    for r, self_path in ((r_en, en), (r_fr, fr)):
        assert f'hreflang="en" href="https://spencerlab.tech{en}"' in r.text
        assert f'hreflang="fr" href="https://spencerlab.tech{fr}"' in r.text
        assert f'hreflang="x-default" href="https://spencerlab.tech{en}"' in r.text
        assert f'<link rel="canonical" href="https://spencerlab.tech{self_path}">' in r.text
    # language switcher crosses over
    assert f'class="lang-switch" href="{fr}"' in r_en.text
    assert f'class="lang-switch" href="{en}"' in r_fr.text
    # light mode only
    assert 'name="color-scheme" content="light"' in r_en.text
    assert 'name="color-scheme" content="light"' in r_fr.text


def test_french_services_pricing(client):
    html = client.get("/fr/services").text
    assert "1 000 $ à 5 000 $ CAD" in html and "500 $ à 1 500 $ CAD" in html
    assert "Création de sites web" in html


def test_haiti_landing_moved_under_fr(client):
    r = client.get("/creation-site-web-haiti", follow_redirects=False)
    assert r.status_code == 301
    assert r.headers["location"] == "/fr/creation-site-web-haiti"
    html = client.get("/fr/creation-site-web-haiti").text
    assert '<html lang="fr">' in html and '"@type":"FAQPage"' in html
    assert 'hreflang="en" href="https://spencerlab.tech/services"' in html


def test_sitemap_has_both_languages(client):
    sm = client.get("/sitemap.xml").text
    assert "https://spencerlab.tech/fr/services" in sm
    assert "https://spencerlab.tech/fr/creation-site-web-haiti" in sm
    assert 'hreflang="fr"' in sm and 'hreflang="x-default"' in sm
