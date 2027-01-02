"""
spencerlab.tech — the tech hub.

A small, self-hosted FastAPI blog/vlog over a flat-file journal of technical work, served
publicly through the Cloudflare Tunnel on UbuntuServ. Entries live on disk under
content/entries/<slug>/ (meta.json + body.html + any media) and are loaded at startup.

POST /api/publish lets AuditForge and Fieldnote push finalized, sanitized documents
straight in; see the README for the request shape and its three guards.

A background task samples the host and runs the HA agents for the live lab panel (app/lab.py);
app/activity.py merges content and runtime events into the activity feed.
app/visitors.py logs page views (IP, location, referrer, device) for GET /api/visitors.
app/minecraft.py pings the homelab Minecraft server for the live card on /projects.
"""
from __future__ import annotations

import asyncio
import hmac
import json
import math
import os
import re
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import Body, FastAPI, Header, HTTPException, Request
from fastapi.responses import (FileResponse, HTMLResponse, JSONResponse, PlainTextResponse,
                               RedirectResponse, Response)
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.activity import Activity
from app.content import (CAT_BY_SLUG, CATEGORIES, MEDIA_TYPES, extract_inline_images,
                         load_entries, media_path, search)
from app.lab import Lab
from app.minecraft import Minecraft
from app import i18n
from app.projects import PROJECTS
from app.security import scan_secrets
from app.visitors import Visitors

ROOT = Path(__file__).resolve().parent.parent
CONTENT = Path(os.environ.get("HUB_CONTENT_DIR") or ROOT / "content" / "entries")
BASE_URL = os.environ.get("HUB_BASE_URL", "https://spencerlab.tech").rstrip("/")
DATA = Path(os.environ.get("HUB_DATA_DIR") or ROOT / "data")
PER_PAGE = 9

_ENTRIES: list[dict] = []
LAB = Lab(BASE_URL)
MINECRAFT = Minecraft()
ACTIVITY = Activity(DATA, ROOT)
VISITS = Visitors(DATA, site_host=BASE_URL.split("://", 1)[-1].split("/")[0])

CONTACT_EMAIL = "spencerawlson.spad@gmail.com"

# Paid services offered from the lab. Prices are Spencer's decisions (Nov 2026), CAD.
# Home servers are built in person in Montréal; websites are built remotely.
# Hardware is at cost on top of the build price. The Pro / Business tiers include
# 30 days of follow-up support. Proof links point at the lab write-ups (and the
# live sites) that show the work has actually been done — no stock photos, no
# invented testimonials. A dedicated @spencerlab.tech address replaces
# CONTACT_EMAIL once it exists; until then enquiries go to the address above.
SERVICES = [
    {
        "id": "home-servers",
        "name": "Mini home servers",
        "tag": "Local · Montréal, in person",
        "range": "$500–$1,500 CAD",
        "icon": "hammer",
        "blurb": "A small server that lives in your home and does real work — file storage, "
                 "media, backups, ad-blocking, a game server — installed, secured and handed "
                 "over with a walkthrough. Built on the same Proxmox setup that runs this "
                 "site's lab.",
        "note": "Hardware is at cost on top of the build price — you buy it, or I source it for you.",
        "subject": "Mini home server build",
        "tiers": [
            {"name": "Essential", "price": "from $500", "items": [
                "Mini PC or repurposed machine, Proxmox VE installed",
                "1–2 VMs or containers (file server / media / Pi-hole)",
                "Backups configured",
                "Secure remote access (Cloudflare Tunnel or ZeroTier)",
                "Handover walkthrough",
            ]},
            {"name": "Pro", "price": "up to $1,500", "items": [
                "Everything in Essential",
                "NAS storage setup",
                "Minecraft or game server",
                "Monitoring + alerts",
                "30 days of follow-up support",
            ]},
        ],
        "proof": [
            {"t": "Proxmox & GNS3 homelab plan", "u": "/built/proxmox-gns3-homelab-implementation-plan"},
            {"t": "A third Proxmox host", "u": "/built/proxmox-third-host"},
            {"t": "Nightly backups to the Time Capsule", "u": "/administered/homelab-backups-time-capsule"},
            {"t": "Minecraft server with Crafty", "u": "/administered/minecraft-server-crafty"},
        ],
    },
    {
        "id": "websites",
        "name": "Website builds",
        "tag": "Remote",
        "range": "$1,000–$5,000 CAD",
        "icon": "grid",
        "blurb": "A fast, mobile-friendly site built and shipped by the same hands that built "
                 "Road to CISSP, Kay Ayiti and ShipItAyiti — for clients in Montréal, Haiti and "
                 "the diaspora, from a one-page landing to a full business site.",
        "note": "Price depends on complexity — a landing page starts at $1,000, a full business "
                "site runs up to $5,000. Scope and a fixed price are agreed before any work starts.",
        "subject": "Website build",
        "tiers": [
            {"name": "Landing page", "price": "from $1,000", "items": [
                "One-page site, copy + design",
                "Contact form",
                "Hosted and live",
                "Mobile-friendly",
            ]},
            {"name": "Business website", "price": "up to $5,000", "items": [
                "Everything in Landing page",
                "Multi-page site",
                "Blog or catalogue",
                "SEO basics",
                "Analytics",
                "30 days of fixes included",
            ]},
        ],
        "proof": [
            {"t": "Road to CISSP — the build write-up", "u": "/built/road-to-cissp"},
            {"t": "road2cissp.com — live", "u": "https://road2cissp.com"},
            {"t": "kayayiti.app — live", "u": "https://kayayiti.app"},
            {"t": "farelune.com — live", "u": "https://farelune.com"},
        ],
    },
]


def _log_sweep_change(previous: dict | None, current: dict) -> None:
    """Only a CHANGE of state is news; a steady nominal sweep every 5 minutes is not."""
    was = (previous or {}).get("attention", 0)
    now = current["attention"]
    if previous is None or (now > 0) != (was > 0):
        flagged = [r["agent"] for r in current["results"] if r["status"] == "attention"]
        ACTIVITY.record("agents", f"HA agents: {now} of {len(current['results'])} flagged attention"
                        if now else f"HA agents: all {len(current['results'])} nominal",
                        url="/lab", detail=", ".join(flagged) or None)


LAB._on_sweep = _log_sweep_change


def reload_entries() -> None:
    global _ENTRIES
    _ENTRIES = load_entries(CONTENT)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    reload_entries()
    await asyncio.to_thread(VISITS.purge)
    task = None
    if not os.environ.get("HUB_LAB_DISABLED"):
        ACTIVITY.record_deploy()
        task = asyncio.create_task(LAB.loop())
    yield
    if task:
        task.cancel()


app = FastAPI(title="spencerlab.tech", docs_url=None, redoc_url=None, openapi_url=None,
              lifespan=lifespan)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))
templates.env.globals["year"] = date.today().year
templates.env.globals["base_url"] = BASE_URL


@app.middleware("http")
async def _log_visit(request: Request, call_next):
    response = await call_next(request)
    if not os.environ.get("HUB_VISITS_DISABLED") and VISITS.should_record(
            request.method, request.url.path, response.status_code,
            response.headers.get("content-type", ""), request.headers):
        await asyncio.to_thread(
            VISITS.record, path=request.url.path, query=request.url.query,
            status=response.status_code, client_host=request.client.host if request.client else "",
            headers=request.headers)
    return response


def _pretty_date(value: str) -> str:
    try:
        d = date.fromisoformat(value)
    except (TypeError, ValueError):
        return value or ""
    return f"{d:%b} {d.day}, {d.year}"


templates.env.filters["pretty_date"] = _pretty_date


def _duration(seconds: int) -> str:
    d, rem = divmod(int(seconds), 86400)
    h, rem = divmod(rem, 3600)
    return f"{d}d {h}h" if d else (f"{h}h {rem // 60}m" if h else f"{rem // 60}m")


templates.env.filters["duration"] = _duration


def _topics(lang: str = "en") -> list[dict]:
    base = [dict(c, count=sum(e["category"] == c["slug"] for e in _ENTRIES)) for c in CATEGORIES]
    return i18n.localize_topics(base, lang)


def _lang_of(path: str) -> str:
    return "fr" if path == "/fr" or path.startswith("/fr/") else "en"


def _alternates(path: str) -> tuple[str, str]:
    """(en_path, fr_path) for a page path. The Haiti landing is French-only;
    its English counterpart is /services."""
    clean = "/" if path == "/" else path.rstrip("/")
    if clean in ("/fr/creation-site-web-haiti", "/creation-site-web-haiti"):
        return "/services", "/fr/creation-site-web-haiti"
    if clean == "/fr":
        return "/", "/fr"
    if clean.startswith("/fr/"):
        return clean[3:], clean
    return clean, "/fr" if clean == "/" else "/fr" + clean


def _render(request: Request, name: str, ctx: dict, status_code: int = 200) -> HTMLResponse:
    path = request.url.path
    lang = ctx.get("lang") or _lang_of(path)
    en_path, fr_path = _alternates(path)
    ctx.setdefault("lang", lang)
    ctx.setdefault("t", i18n.strings(lang))
    ctx.setdefault("pfx", "/fr" if lang == "fr" else "")
    ctx.setdefault("alt_en", BASE_URL + en_path)
    ctx.setdefault("alt_fr", BASE_URL + fr_path)
    ctx.setdefault("switch_url", en_path if lang == "fr" else fr_path)
    ctx.setdefault("canonical_url", BASE_URL + ("/" if path == "/" else path.rstrip("/")))
    ctx.setdefault("og_image", f"{BASE_URL}/media/project-zero/key-art.jpg")
    ctx.setdefault("topics", _topics(lang))
    ctx.setdefault("year", date.today().year)   # per request, so the footer turns over on Jan 1
    ctx.setdefault("nav", None)
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)


def _paginate(items: list[dict], page: int) -> tuple[list[dict], dict]:
    pages = max(1, math.ceil(len(items) / PER_PAGE))
    if page < 1 or page > pages:
        raise HTTPException(404)
    start = (page - 1) * PER_PAGE
    return items[start:start + PER_PAGE], {"page": page, "pages": pages, "total": len(items)}


def _listing(request: Request, items: list[dict], page: int, **ctx) -> HTMLResponse:
    shown, pager = _paginate(items, page)
    return _render(request, "list.html", {"entries": shown, "pager": pager, **ctx})


@app.exception_handler(StarletteHTTPException)
async def _http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404 and not request.url.path.startswith(("/api/", "/media/", "/static/")):
        lang = _lang_of(request.url.path)
        return _render(request, "404.html",
                       {"recent": i18n.localize_entries(_ENTRIES[:3], lang), "lang": lang},
                       status_code=404)
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


# --- Pages (English at the root, French under /fr) --------------------------------

_SEO = {
    "en": {
        "home_t": "SpencerLab — Website builds & home servers in Montréal, for Haiti & remote",
        "home_d": "Website development for Haitian businesses and the diaspora, mini home servers built in person in Montréal, and build logs from a working homelab. English, français, kreyòl.",
        "projects_t": "Projects — ShipItAyiti, Kay Ayiti, Road to CISSP & more | SpencerLab",
        "projects_d": "Live products built by SpencerLab: ShipItAyiti and Kay Ayiti for Haiti, Road to CISSP, Farelune, Project Zero — each with its build write-up.",
        "services_t": "Website Development & Home Server Builds — Montréal, Haiti & Remote | SpencerLab",
        "services_d": "Création de site web pour entreprises haïtiennes et la diaspora, website builds $1,000–$5,000 CAD remote, mini home servers $500–$1,500 CAD in Montréal. Fixed price agreed first.",
    },
    "fr": {
        "home_t": "SpencerLab — Création de sites web et serveurs maison à Montréal, pour Haïti et à distance",
        "home_d": "Création de site web pour entreprises haïtiennes et la diaspora, mini serveurs maison construits en personne à Montréal, et journaux de construction d'un labo maison en activité. Français, English, kreyòl.",
        "projects_t": "Projets — ShipItAyiti, Kay Ayiti, Road to CISSP et plus | SpencerLab",
        "projects_d": "Produits en ligne construits par SpencerLab : ShipItAyiti et Kay Ayiti pour Haïti, Road to CISSP, Farelune, Project Zero — chacun avec son article de construction.",
        "services_t": "Création de sites web et serveurs maison — Montréal, Haïti et à distance | SpencerLab",
        "services_d": "Création de site web pour entreprises haïtiennes et la diaspora, sites web de 1 000 $ à 5 000 $ CAD à distance, mini serveurs maison de 500 $ à 1 500 $ CAD à Montréal. Prix fixe convenu d'abord.",
    },
}

_LISTING = {
    "en": {"posts_k": "Archive", "posts_h": "All posts",
           "posts_i": "Every write-up and video, newest first.",
           "videos_k": "Vlog", "videos_h": "Videos",
           "videos_i": "Build logs and walkthroughs on camera — recorded in the lab, hosted here.",
           "videos_e": "No videos yet. The first build log is being recorded.",
           "tag_k": "Tag", "tag_i": "{n} post{s} tagged {tag}.",
           "cat_e": "Nothing in {name} yet — it lands here when it's written up."},
    "fr": {"posts_k": "Archives", "posts_h": "Tous les articles",
           "posts_i": "Chaque article et vidéo, du plus récent au plus ancien.",
           "videos_k": "Vlog", "videos_h": "Vidéos",
           "videos_i": "Journaux de construction et visites guidées en vidéo — enregistrés dans le labo, hébergés ici.",
           "videos_e": "Pas encore de vidéos. Le premier journal vidéo est en enregistrement.",
           "tag_k": "Étiquette", "tag_i": "{n} article{s} avec l'étiquette {tag}.",
           "cat_e": "Rien dans {name} pour l'instant — ça arrivera ici une fois écrit."},
}


_CAROUSEL = ["road-to-cissp", "shipitayiti", "kay-ayiti", "axionory",
             "farelune", "project-zero", "zaka-3d"]


def _carousel(lang: str):
    by_slug = {e["slug"]: i18n.localize_entry(e, lang) for e in _ENTRIES}
    proj = {p["slug"]: p for p in PROJECTS}
    cards = []
    for slug in _CAROUSEL:
        if slug == "axionory":  # bench-log product; no write-up entry yet
            cards.append({"slug": slug, "name": "Axionory",
                          "kind": "Outils marketing" if lang == "fr" else "Marketing tools",
                          "blurb": ("Outils marketing, construits et hébergés à l'interne."
                                    if lang == "fr" else
                                    "Marketing tools, built and hosted in-house."),
                          "link": "https://axionory.com", "entry": None})
            continue
        p = dict(i18n.localize_project(proj[slug], lang))
        p["entry"] = by_slug.get(p.get("post"))
        cards.append(p)
    return cards


def _home(request: Request, lang: str):
    entries = i18n.localize_entries(_ENTRIES, lang)
    posts = [e for e in entries if e["type"] == "post"]
    return _render(request, "home.html", {
        "lang": lang,
        "featured": entries[0] if entries else None,
        "latest": entries[1:7],
        "videos": [e for e in entries if e["type"] == "video"][:3],
        "total_posts": len(posts), "total": len(entries),
        "lab": LAB.status(), "activity": ACTIVITY.feed(_ENTRIES, limit=8),
        "building": [e for e in entries if e.get("status") in ("in-progress", "planned")][:3],
        "services": i18n.services_for(lang, SERVICES), "carousel": _carousel(lang),
        "seo_title": _SEO[lang]["home_t"], "seo_desc": _SEO[lang]["home_d"],
    })


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return _home(request, "en")


@app.get("/fr", response_class=HTMLResponse)
def home_fr(request: Request):
    return _home(request, "fr")


def _all_posts(request: Request, lang: str, page: int):
    L = _LISTING[lang]
    return _listing(request, i18n.localize_entries(_ENTRIES, lang), page, nav="posts",
                    kicker=L["posts_k"], heading=L["posts_h"], intro=L["posts_i"],
                    base=("/fr" if lang == "fr" else "") + "/posts", lang=lang)


@app.get("/posts", response_class=HTMLResponse)
def all_posts(request: Request, page: int = 1):
    return _all_posts(request, "en", page)


@app.get("/fr/posts", response_class=HTMLResponse)
def all_posts_fr(request: Request, page: int = 1):
    return _all_posts(request, "fr", page)


def _videos(request: Request, lang: str, page: int):
    L = _LISTING[lang]
    vids = [e for e in i18n.localize_entries(_ENTRIES, lang) if e["type"] == "video"]
    return _listing(request, vids, page, nav="videos", kicker=L["videos_k"],
                    heading=L["videos_h"], intro=L["videos_i"],
                    base=("/fr" if lang == "fr" else "") + "/videos",
                    empty=L["videos_e"], lang=lang)


@app.get("/videos", response_class=HTMLResponse)
def videos(request: Request, page: int = 1):
    return _videos(request, "en", page)


@app.get("/fr/videos", response_class=HTMLResponse)
def videos_fr(request: Request, page: int = 1):
    return _videos(request, "fr", page)


@app.get("/topics", response_class=HTMLResponse)
def topics(request: Request):
    return _render(request, "topics.html", {"nav": "topics", "lang": "en"})


@app.get("/fr/topics", response_class=HTMLResponse)
def topics_fr(request: Request):
    return _render(request, "topics.html", {"nav": "topics", "lang": "fr"})


def _by_tag(request: Request, lang: str, tag: str, page: int):
    tagged = [e for e in _ENTRIES if tag.lower() in (t.lower() for t in e["tags"])]
    if not tagged:
        raise HTTPException(404)
    L = _LISTING[lang]
    return _listing(request, i18n.localize_entries(tagged, lang), page, kicker=L["tag_k"],
                    heading=f"#{tag}",
                    intro=L["tag_i"].format(n=len(tagged),
                                            s="s" if len(tagged) != 1 else "", tag=tag),
                    base=f"{'/fr' if lang == 'fr' else ''}/tags/{quote(tag)}", lang=lang)


@app.get("/tags/{tag:path}", response_class=HTMLResponse)   # :path — some tags contain "/"
def by_tag(request: Request, tag: str, page: int = 1):
    return _by_tag(request, "en", tag, page)


@app.get("/fr/tags/{tag:path}", response_class=HTMLResponse)
def by_tag_fr(request: Request, tag: str, page: int = 1):
    return _by_tag(request, "fr", tag, page)


def _search_page(request: Request, lang: str, q: str):
    q = q.strip()[:120]
    results = i18n.localize_entries(search(_ENTRIES, q), lang) if q else []
    return _render(request, "search.html",
                   {"q": q, "results": results, "robots": "noindex,follow", "lang": lang})


@app.get("/search", response_class=HTMLResponse)
def search_page(request: Request, q: str = ""):
    return _search_page(request, "en", q)


@app.get("/fr/search", response_class=HTMLResponse)
def search_page_fr(request: Request, q: str = ""):
    return _search_page(request, "fr", q)


def _about(request: Request, lang: str):
    return _render(request, "about_fr.html" if lang == "fr" else "about.html",
                   {"nav": "about", "lang": lang, "total": len(_ENTRIES),
                    "visits_on": not os.environ.get("HUB_VISITS_DISABLED"),
                    "retain_days": VISITS.retain_days})


@app.get("/about", response_class=HTMLResponse)
def about(request: Request):
    return _about(request, "en")


@app.get("/fr/about", response_class=HTMLResponse)
def about_fr(request: Request):
    return _about(request, "fr")


def _lab_page(request: Request, lang: str):
    return _render(request, "lab.html",
                   {"nav": "lab", "lang": lang, "lab": LAB.status(),
                    "activity": ACTIVITY.feed(_ENTRIES, limit=30)})


@app.get("/lab", response_class=HTMLResponse)
def lab_page(request: Request):
    return _lab_page(request, "en")


@app.get("/fr/lab", response_class=HTMLResponse)
def lab_page_fr(request: Request):
    return _lab_page(request, "fr")


def _projects_page(request: Request, lang: str):
    by_slug = {e["slug"]: i18n.localize_entry(e, lang) for e in _ENTRIES}
    projects = [dict(i18n.localize_project(p, lang), entry=by_slug.get(p.get("post")))
                for p in PROJECTS]
    return _render(request, "projects.html",
                   {"nav": "projects", "lang": lang, "projects": projects,
                    "minecraft": MINECRAFT.status(),
                    "seo_title": _SEO[lang]["projects_t"],
                    "seo_desc": _SEO[lang]["projects_d"]})


@app.get("/projects", response_class=HTMLResponse)
def projects_page(request: Request):
    return _projects_page(request, "en")


@app.get("/fr/projects", response_class=HTMLResponse)
def projects_page_fr(request: Request):
    return _projects_page(request, "fr")


def _services_page(request: Request, lang: str):
    return _render(request, "services.html",
                   {"nav": "services", "lang": lang,
                    "services": i18n.services_for(lang, SERVICES), "email": CONTACT_EMAIL,
                    "seo_title": _SEO[lang]["services_t"],
                    "seo_desc": _SEO[lang]["services_d"]})


@app.get("/services", response_class=HTMLResponse)
def services_page(request: Request):
    return _services_page(request, "en")


@app.get("/fr/services", response_class=HTMLResponse)
def services_page_fr(request: Request):
    return _services_page(request, "fr")


@app.get("/fr/creation-site-web-haiti", response_class=HTMLResponse)
def haiti_page(request: Request):
    return _render(request, "haiti.html",
                   {"nav": "services", "services": i18n.services_for("fr", SERVICES),
                    "email": CONTACT_EMAIL, "lang": "fr",
                    "seo_title": "Création de site web en Haïti et pour la diaspora | SpencerLab",
                    "seo_desc": "Création de site web pour entreprises haïtiennes et la diaspora : site vitrine ou boutique, en français, anglais ou kreyòl. Prix fixe en dollars canadiens, convenu avant de commencer."})


@app.get("/creation-site-web-haiti")
def haiti_page_legacy():
    # The French landing moved under /fr with the bilingual site; keep the old URL alive.
    return RedirectResponse("/fr/creation-site-web-haiti", status_code=301)


@app.get("/api/minecraft")
def minecraft_api():
    return JSONResponse(MINECRAFT.status(), headers={"Cache-Control": "no-store"})


@app.get("/stats", response_class=HTMLResponse)
def stats_page(request: Request):
    """The visitor dashboard shell. It holds no data: the page asks for the stats token and
    reads /api/visitors in the browser, so the HTML itself is safe to serve to anyone."""
    return _render(request, "stats.html", {})


@app.get("/api/lab")
def lab_api():
    return JSONResponse(LAB.status(), headers={"Cache-Control": "no-store"})


def _require_token(env_var: str, authorization: str, what: str) -> None:
    """Bearer-token gate. No token configured means the endpoint is off entirely."""
    token = os.environ.get(env_var)
    if not token:
        raise HTTPException(503, f"{what} is disabled ({env_var} is not set)")
    if not hmac.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401, "missing or invalid bearer token")


@app.get("/api/visitors")
def visitors_api(days: int = 30, recent: int = 50, authorization: str = Header(default="")):
    """Who visited and from where. Private: needs HUB_STATS_TOKEN, a separate token from publishing."""
    _require_token("HUB_STATS_TOKEN", authorization, "visitor stats")
    return JSONResponse(VISITS.summary(days=max(1, min(days, 365)), recent=max(0, min(recent, 500))),
                        headers={"Cache-Control": "no-store"})


@app.get("/api/visitors/live")
def visitors_live_api(since: int | None = None, authorization: str = Header(default="")):
    """The live feed for /stats and the console: visits after `since` plus who's active now.
    Poll it; the first call (no `since`) just returns the cursor to start from."""
    _require_token("HUB_STATS_TOKEN", authorization, "visitor stats")
    return JSONResponse(VISITS.live(since_id=since), headers={"Cache-Control": "no-store"})


@app.get("/healthz")
def healthz():
    return JSONResponse({"status": "ok", "entries": len(_ENTRIES)})


@app.get("/media/{slug}/{name}")
def media(slug: str, name: str):
    f = media_path(CONTENT, slug, name)
    if not f:
        raise HTTPException(404)
    return FileResponse(f, media_type=MEDIA_TYPES[f.suffix.lower()],
                        headers={"Cache-Control": "public, max-age=604800"})


# --- Feeds -----------------------------------------------------------------------

def _rfc822(d: str) -> str:
    try:
        dt = datetime.combine(date.fromisoformat(d), datetime.min.time(), timezone.utc)
    except (TypeError, ValueError):
        dt = datetime.now(timezone.utc)
    return format_datetime(dt)


@app.get("/feed.xml")
def feed(request: Request):
    return _feed("en")


@app.get("/fr/feed.xml")
def feed_fr(request: Request):
    return _feed("fr")


def _feed(lang: str):
    entries = i18n.localize_entries(_ENTRIES[:30], lang)
    body = templates.get_template("feed.xml").render(
        entries=entries, base=BASE_URL, rfc822=_rfc822, lang=lang,
        built=_rfc822(_ENTRIES[0]["date"]) if _ENTRIES else _rfc822(""))
    return Response(body, media_type="application/rss+xml")


@app.get("/sitemap.xml")
def sitemap():
    paths = ["/", "/posts", "/videos", "/topics", "/projects", "/services", "/lab", "/about"]
    paths += [f"/{c['slug']}" for c in CATEGORIES] + [e["url"] for e in _ENTRIES]
    out = []
    for p in paths:
        en, fr = _alternates(p)
        for loc in (en, fr):
            out.append(
                f"<url><loc>{BASE_URL}{loc}</loc>"
                f'<xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}{en}"/>'
                f'<xhtml:link rel="alternate" hreflang="fr" href="{BASE_URL}{fr}"/>'
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}{en}"/></url>')
    # French-only Haiti landing (English counterpart is /services).
    out.append(
        f"<url><loc>{BASE_URL}/fr/creation-site-web-haiti</loc>"
        f'<xhtml:link rel="alternate" hreflang="fr" href="{BASE_URL}/fr/creation-site-web-haiti"/>'
        f'<xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}/services"/>'
        f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}/services"/></url>')
    return Response('<?xml version="1.0" encoding="UTF-8"?>'
                    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                    'xmlns:xhtml="http://www.w3.org/1999/xhtml">'
                    + "".join(out) + "</urlset>",
                    media_type="application/xml")


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return f"User-agent: *\nDisallow: /api/\nDisallow: /stats\nSitemap: {BASE_URL}/sitemap.xml\n"


# --- Topic + post pages (catch-all shapes, so they come after the fixed routes) ----

def _category(request: Request, lang: str, cat: str, page: int):
    if cat not in CAT_BY_SLUG:
        raise HTTPException(404)
    c = i18n.localize_topics([CAT_BY_SLUG[cat]], lang)[0]
    L = _LISTING[lang]
    return _listing(request,
                    i18n.localize_entries([e for e in _ENTRIES if e["category"] == cat], lang),
                    page, nav="topics", kicker=i18n.strings(lang)["nav_topics"],
                    heading=c["name"], intro=c["blurb"],
                    base=f"{'/fr' if lang == 'fr' else ''}/{cat}", current_cat=cat, lang=lang,
                    empty=L["cat_e"].format(name=c["name"]))


@app.get("/{cat}", response_class=HTMLResponse)
def category(request: Request, cat: str, page: int = 1):
    return _category(request, "en", cat, page)


@app.get("/fr/{cat}", response_class=HTMLResponse)
def category_fr(request: Request, cat: str, page: int = 1):
    return _category(request, "fr", cat, page)


def _entry_page(request: Request, lang: str, cat: str, slug: str):
    idx = next((i for i, e in enumerate(_ENTRIES)
                if e["slug"] == slug and e["category"] == cat), None)
    if idx is None:
        raise HTTPException(404)
    post = i18n.localize_entry(_ENTRIES[idx], lang)
    related = [i18n.localize_entry(e, lang) for e in _ENTRIES if e is not _ENTRIES[idx] and
               (e["category"] == cat or set(e["tags"]) & set(_ENTRIES[idx]["tags"]))][:3]
    return _render(request, "post.html", {
        "entry": post, "nav": "posts", "lang": lang, "related": related,
        "newer": i18n.localize_entry(_ENTRIES[idx - 1], lang) if idx > 0 else None,
        "older": i18n.localize_entry(_ENTRIES[idx + 1], lang) if idx + 1 < len(_ENTRIES) else None,
        "canonical": f"{BASE_URL}{post['url']}",
        "seo_title": f"{post['title']} | SpencerLab", "seo_desc": post["summary"],
    })


@app.get("/{cat}/{slug}", response_class=HTMLResponse)
def entry(request: Request, cat: str, slug: str):
    return _entry_page(request, "en", cat, slug)


@app.get("/fr/{cat}/{slug}", response_class=HTMLResponse)
def entry_fr(request: Request, cat: str, slug: str):
    return _entry_page(request, "fr", cat, slug)


# --- The publish pipeline ----------------------------------------------------------
_SLUG_OK = re.compile(r"[^a-z0-9]+")
_SOURCES = {"auditforge", "fieldnote", "hand"}
_STATUSES = {"planned", "in-progress", "complete"}


def _safe_slug(text: str) -> str:
    s = _SLUG_OK.sub("-", (text or "").lower()).strip("-")[:80]
    if not s or s in {".", ".."}:
        raise HTTPException(422, "could not derive a safe slug from the title")
    return s


def _write_entry(meta: dict, body_html: str, files: dict[str, bytes]) -> None:
    d = CONTENT / meta["slug"]
    d.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (d / name).write_bytes(data)
    (d / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (d / "body.html").write_text(body_html, encoding="utf-8")


@app.post("/api/publish")
def publish(payload: dict = Body(...), authorization: str = Header(default="")):
    """Receive a finalized, sanitized entry from AuditForge / Fieldnote (or by hand).

    Guarded three ways: a bearer token, an explicit clearance flag the source tool sets
    only after ITS own sensitivity gate passes, and an automated secret scan as a backstop.
    Disabled entirely unless HUB_PUBLISH_TOKEN is set — no token, no endpoint.
    An existing slug is only overwritten when the caller sends "replace": true.
    """
    _require_token("HUB_PUBLISH_TOKEN", authorization, "publish")

    for field in ("title", "category", "summary", "body_html", "source"):
        if not isinstance(payload.get(field), str) or not payload[field].strip():
            raise HTTPException(422, f"missing required field: {field}")
    if payload["category"] not in CAT_BY_SLUG:
        raise HTTPException(422, f"unknown category {payload['category']!r}")
    if payload["source"] not in _SOURCES:
        raise HTTPException(422, f"source must be one of {sorted(_SOURCES)}")
    if not isinstance(payload.get("tags", []), list):
        raise HTTPException(422, "tags must be a list")
    if payload.get("slug") is not None and not isinstance(payload["slug"], str):
        raise HTTPException(422, "slug must be a string")
    if payload.get("date"):
        try:
            # Normalised, so "20261014" is stored as "2026-10-14" and sorts with the rest.
            payload["date"] = date.fromisoformat(str(payload["date"])).isoformat()
        except ValueError:
            raise HTTPException(422, "date must be YYYY-MM-DD") from None

    # The gate: the source tool must assert its own sensitivity review passed.
    if payload.get("cleared_for_publication") is not True:
        raise HTTPException(
            422,
            "cleared_for_publication must be true — the source tool's sensitivity gate "
            "(AuditForge classification=public/lab; Fieldnote no open secret_findings) must "
            "clear the document before it can be published.",
        )

    if payload.get("status") not in (None, *_STATUSES):
        raise HTTPException(422, f"status must be one of {sorted(_STATUSES)}")
    progress = payload.get("progress")
    if progress is not None and (isinstance(progress, bool) or not isinstance(progress, int)
                                 or not 0 <= progress <= 100):
        raise HTTPException(422, "progress must be an integer 0-100")

    slug = _safe_slug(payload.get("slug") or payload["title"])
    if (CONTENT / slug).exists() and payload.get("replace") is not True:
        raise HTTPException(409, f"an entry with slug {slug!r} already exists; "
                                 "send \"replace\": true to overwrite it")

    # Inline data: images become files, so the page stays light and the scan sees text.
    body_html, files = extract_inline_images(slug, payload["body_html"])

    # Automated backstop. Reports the KIND of match, never the value.
    hits = scan_secrets(payload["title"], payload["summary"], body_html,
                        str(payload.get("update_note") or ""))
    if hits:
        raise HTTPException(422, {"refused": "possible secret or sensitive content", "matched": hits})

    meta = {
        "slug": slug,
        "title": payload["title"],
        "category": payload["category"],
        "date": str(payload.get("date") or date.today().isoformat()),
        "summary": payload["summary"],
        "tags": [str(t) for t in payload.get("tags", [])][:12],
        "source": payload["source"],
    }
    # A replace keeps what the site added on top of the source document (logos, cover, the
    # build-log history) and can append one dated update to that history.
    old_meta_f = CONTENT / slug / "meta.json"
    old = json.loads(old_meta_f.read_text(encoding="utf-8")) if old_meta_f.exists() else {}
    for keep in ("logos", "cover", "video", "poster", "duration", "captions", "status", "progress", "updates"):
        if keep in old:
            meta[keep] = old[keep]
    for field in ("status", "progress"):
        if payload.get(field) is not None:
            meta[field] = payload[field]
    if payload.get("update_note"):
        meta["updates"] = [{"date": date.today().isoformat(), "note": str(payload["update_note"])[:280]},
                           *meta.get("updates", [])]
    _write_entry(meta, body_html, files)
    reload_entries()
    return JSONResponse(
        {"status": "published", "url": f"/{meta['category']}/{slug}", "slug": slug},
        status_code=201,
    )
