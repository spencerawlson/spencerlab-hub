"""
The /projects showcase: the things running in and around the lab, each linking to its
write-up on this site and, where it has one, its own public home.

`post` is an entry slug; the card links to it when that entry exists. `live` names a
live-status widget the page renders on the card (only "minecraft" today).
Order is flagship-first: the live products, then what's in development, then the lab.
"""
from __future__ import annotations

PROJECTS = [
    {"slug": "shipitayiti", "name": "ShipItAyiti", "kind": "Logistics · Platform",
     "logo": "shipitayiti.svg",
     "image": "/media/shipitayiti/logo.png",
     "image_alt": "ShipItAyiti logo: the ShipItAyiti wordmark with a parcel",
     "image_fit": "contain",
     "blurb": "Montréal → Haiti shipping for boxes and barrels, in English, French and Haitian "
              "Creole: portal booking, pickup and public tracking for customers, and a "
              "logistics back office — receiving, consolidation, scan-gated release — behind "
              "the counter. Deployed December 2026.",
     "tags": ["EN · FR · HT", "Booking", "Tracking", "Warehouse ops"],
     "link": "https://shipitayiti.com", "link_text": "shipitayiti.com",
     "post": "shipitayiti", "status": "in-progress"},
    {"slug": "road-to-cissp", "name": "Road to CISSP", "kind": "Learning platform",
     "logo": "road-to-cissp.svg",
     "image": "/media/road-to-cissp/logo.png", "image_alt": "Road to CISSP logo", "image_fit": "contain",
     "blurb": "A study platform from IT fundamentals up to CISSP: guided tracks, career paths, "
              "an AI tutor and interactive labs inside the lessons, with progress synced to "
              "your account. Redesigned December 2026 in a clean academy style.",
     "tags": ["React", "Vite", "FastAPI", "PostgreSQL", "OAuth"],
     "link": "https://road2cissp.com", "link_text": "road2cissp.com",
     "post": "road-to-cissp", "status": "in-progress"},
    {"slug": "kay-ayiti", "name": "Kay Ayiti", "kind": "Housing · Marketplace",
     "logo": "kayayiti.svg",
     "image": "/media/kay-ayiti/logo.png", "image_alt": "Kay Ayiti logo", "image_fit": "contain",
     "blurb": "Free housing listings for Haiti in Haitian Creole, French and English — French "
              "by default, free for everyone, supported by ads instead of listing fees.",
     "tags": ["HT · FR · EN", "Housing", "Free", "Ad-supported"],
     "link": "https://kayayiti.app", "link_text": "kayayiti.app",
     "post": "kay-ayiti", "status": "in-progress"},
    {"slug": "farelune", "name": "Farelune", "kind": "Travel · Affiliate",
     "logo": "farelune.svg",
     "image": "/media/farelune/logo.png", "image_alt": "Farelune logo", "image_fit": "contain",
     "blurb": "Flight comparison in English and French with destination guides: compare "
              "routes and prices through affiliate search, then book with the provider.",
     "tags": ["EN · FR", "Flights", "Destination guides"],
     "link": "https://farelune.com", "link_text": "farelune.com",
     "post": "farelune", "status": "in-progress"},
    {"slug": "zaka-3d", "name": "Zaka 3D", "kind": "AI Creative Workspace · 3D studio",
     "logo": "zaka.svg",
     "image": "/media/zaka-3d/logo.png", "image_alt": "IKO 3D logo", "image_fit": "contain",
     "blurb": "The AI Creative Workspace (app: IKO 3D) — a 3D character studio in the "
              "browser: studio lighting, joint-by-joint posing or pose-from-photo "
              "(MediaPipe, on-device), GLB/VRM character import, faces and expressions, "
              "keyframe animation, and still/video/GLB/STL export. No accounts, no backend.",
     "tags": ["3D", "Three.js", "WebGL", "Animation"],
     "post": "zaka-3d", "status": "in-progress"},
    {"slug": "project-zero", "name": "Project Zero", "kind": "Game · In development",
     "logo": "project-zero.svg",
     "image": "/media/project-zero/key-art.jpg",
     "image_alt": "Project Zero key art: a white robot stands on a rain-slick neon street "
                  "in the robot city of NEXUS-01 at night",
     "blurb": "A free-to-play open-world Roblox game set in a robot city: jobs, missions, "
              "driving, a rescue loop and a goals system. Built with Rojo and Luau under "
              "automated tests; in private playtest, no public link yet.",
     "tags": ["Roblox", "Luau", "Rojo", "Open world"],
     "post": "project-zero", "status": "in-progress"},
    {"slug": "anima", "name": "Anima", "kind": "Game · In development",
     "logo": "anima.svg",
     "image": "/media/anima/logo.png", "image_alt": "Anima logo", "image_fit": "contain",
     "blurb": "An open-world narrative game whose differentiator is the Witness: the world "
              "notices what you do and the story answers. Built by a small team working "
              "alongside AI agents.",
     "tags": ["Narrative", "Open world", "AI agents"],
     "post": "anima", "status": "in-progress"},
    {"slug": "ventoryn", "name": "Ventoryn", "kind": "AI agents · In development",
     "logo": "ventoryn.svg",
     "image": "/media/ventoryn/logo.png", "image_alt": "Ventoryn logo", "image_fit": "contain",
     "blurb": "An AI-agent platform that drafts website fixes and content for human approval: "
              "agents propose, people decide, nothing ships unapproved. Rebrand pending.",
     "tags": ["AI agents", "Human-in-the-loop", "Websites"],
     "post": "ventoryn", "status": "in-progress"},
    {"slug": "s-r-spady", "name": "S. R. Spady", "kind": "Personal site",
     "logo": "srspady.svg",
     "image": "/media/s-r-spady/logo.png", "image_alt": "S. R. Spady logo", "image_fit": "contain",
     "blurb": "A lifelong personal site built as a digital museum — rooms and exhibits for a "
              "life's work, designed to accumulate for decades. Built November 2026; not "
              "public yet.",
     "tags": ["Personal site", "Archive", "Digital museum"],
     "post": "s-r-spady", "status": "in-progress"},
    {"slug": "proofflow", "name": "ProofFlow", "kind": "Logistics · In development",
     "logo": "proofflow.svg",
     "image": "/media/proofflow/logo.png", "image_alt": "ProofFlow logo", "image_fit": "contain",
     "blurb": "Proof of delivery and fleet tracking: evidence captured at handover, attached "
              "to the shipment, with a live picture of the fleet. In development.",
     "tags": ["Proof of delivery", "Fleet tracking", "Logistics"],
     "post": "proofflow", "status": "in-progress"},
    {"slug": "aegis-cloudops", "name": "Aegis CloudOps", "kind": "Cloud · SaaS",
     "logo": "aegis.png",
     "blurb": "AI-assisted cloud operations: live health, cost anomalies and security findings, "
              "with consented fixes. New: a Cloud Migration Readiness assessment. Production now "
              "runs in this homelab behind a Cloudflare Tunnel.",
     "tags": ["Python", "FastAPI", "React", "PostgreSQL", "Docker", "Caddy"],
     "link": "https://aegiscloudops.io", "link_text": "aegiscloudops.io",
     "post": "the-great-migration"},
    {"slug": "fishing-rod-terminal", "name": "Fishing Rod Terminal", "kind": "SaaS · Data",
     "logo": "fishingrod.png",
     "blurb": "A market-intelligence terminal: live signals, per-asset bias, macro-cycle scoring "
              "and scenario analytics. It shares the Aegis backend, so it moved into the lab too.",
     "tags": ["Python", "FastAPI", "WebSockets", "PostgreSQL"],
     "link": "https://fishingrodterminal.io", "link_text": "fishingrodterminal.io",
     "post": "aegis-market-readiness-review"},
    {"slug": "domainfolio", "name": "Domainfolio", "kind": "Side project",
     "logo": "domainfolio.svg",
     "image": "/media/domainfolio/logo.png", "image_alt": "Domainfolio logo", "image_fit": "contain",
     "blurb": "One self-hosted app that serves a for-sale page for every domain I own, routed on "
              "the Host header, with an offers inbox and per-domain visit stats — and a "
              "marketplace in development.",
     "tags": ["Next.js", "TypeScript", "SQLite", "Docker", "Cloudflare Tunnel"],
     "link": "https://domainfolio.site", "link_text": "domainfolio.site",
     "post": "domainfolio", "status": "in-progress"},
    {"slug": "proxmox-third-node", "name": "A third Proxmox host", "kind": "Homelab",
     "logo": "proxmox.svg",
     "blurb": "A third machine running Proxmox VE as a standalone host, separate from the "
              "two-node cluster. It runs the Minecraft server and, since the Great Migration, "
              "production for Aegis and Fishing Rod, backed up nightly to the Time Capsule.",
     "tags": ["Proxmox VE", "KVM", "vzdump"],
     "post": "proxmox-third-host", "status": "in-progress"},
    {"slug": "minecraft", "name": "Minecraft server", "kind": "Self-hosted",
     "logo": "minecraft.svg",
     "blurb": "A Paper server on its own VM, managed through Crafty Controller. Geyser lets "
              "phones and consoles (Bedrock) join the same world as Java players.",
     "tags": ["Paper", "Geyser", "Crafty Controller"],
     "post": "minecraft-server-crafty", "live": "minecraft"},
]
