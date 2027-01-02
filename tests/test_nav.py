"""Combined menu: Explore (Posts/Videos/Topics) + Work (Projects/Lab) + About.

Services is also a top-level nav item (Spencer ruling Jan 1 2027) beside the
Start a project CTA (same /services page); the footer
keeps every link. Mobile menu mirrors the same two groups with headings.
"""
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


def _header(html):
    return html.split("<main")[0]


@pytest.mark.parametrize("path,explore,work,cta", [
    ("/", "Explore", "Work", "Start a project"),
    ("/fr", "Explorer", "Réalisations", "Démarrer un projet"),
])
def test_combined_menu_groups(client, path, explore, work, cta):
    head = _header(client.get(path).text)
    pfx = "/fr" if path == "/fr" else ""
    # two dropdown groups + top-level Services + About + CTA
    assert head.count('class="nav-group"') == 2
    assert explore in head and work in head and cta in head
    for slug in ("posts", "videos", "topics", "projects", "lab", "about", "services"):
        assert f'href="{pfx}/{slug}"' in head
    # Services: main nav + mobile menu + mobile CTA + head button
    assert head.count(f'href="{pfx}/services"') == 4
    assert ">Services</a>" in head
    # mobile menu mirrors the groups with headings
    assert head.count('class="mobile-nav-head"') == 2


def test_active_group_marked(client):
    head = _header(client.get("/posts").text)
    assert '<summary class="active">Explore' in head
    assert 'href="/posts" aria-current="page"' in head
    head = _header(client.get("/projects").text)
    assert '<summary class="active">Work' in head


def test_console_cursor_sits_after_text():
    css = open("static/site.css").read()
    js = open("static/console.js").read()
    # Input must not flex-grow (that pushed the idle block cursor to the far edge)
    assert ".console-line input{flex:0 1 auto" in css
    assert "sizeInput" in js and "input.style.width = input.value.length + 'ch'" in js
    # No placeholder text: empty line is just prompt + cursor behind the $
    home = open("templates/home.html").read()
    assert "placeholder=" not in home.split("data-console-input")[1].split(">")[0]
    assert "input.placeholder" not in js


@pytest.mark.parametrize("path,heading", [("/", "Built and running"),
                                          ("/fr", "Construit et en service")])
def test_work_carousel_on_home(client, path, heading):
    html = client.get(path).text
    assert heading in html and "data-work-track" in html
    for name in ("Road to CISSP", "ShipItAyiti", "Kay Ayiti", "Axionory",
                 "Farelune", "Project Zero", "Zaka 3D"):
        assert name in html
    assert html.count('class="work-card"') == 7
    pfx = "/fr" if path == "/fr" else ""
    assert f'href="{pfx}/projects"' in html
    # carousel sits after the marquee, before the priced services section
    assert html.index("tools-marquee") < html.index("data-work-track") \
        < html.index('id="bench-services"')


def test_services_nav_current_on_services_page(client):
    head = _header(client.get("/services").text)
    assert 'href="/services" aria-current="page">Services</a>' in head
