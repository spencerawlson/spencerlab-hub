"""English/French localisation for SpencerLab.

English lives at the root (/services), French under /fr (/fr/services).
UI strings, services, project blurbs, category names and entry titles/summaries
are translated here; flagship entry bodies ship as content/entries/<slug>/body_fr.html
(loaded by app.content). Entries without a French body show the French title and
summary with a note that the full text is in English.
"""
from __future__ import annotations

import copy
from datetime import date

LANGS = ("en", "fr")

CATEGORY_FR = {
    "built": {"name": "Construit",
              "blurb": "Infrastructure et systèmes montés de zéro — serveurs, réseaux, sites, outils."},
    "repaired": {"name": "Réparé",
                 "blurb": "Ce qui a brisé, comment le diagnostic a été fait et la réparation menée — impasses incluses."},
    "pentested": {"name": "Testé",
                  "blurb": "Sécurité offensive sur cibles de laboratoire et périmètres autorisés — méthode, outils et constats."},
    "assessed": {"name": "Évalué",
                 "blurb": "Revues de posture, audits et évaluations de risque — ce qui a été mesuré et ce que ça signifiait."},
    "administered": {"name": "Administré",
                     "blurb": "Le quotidien de l'exploitation — utilisateurs, services, sauvegardes, surveillance, entretien."},
}

STATUS_FR = {"in-progress": "en cours", "planned": "planifié", "complete": "terminé"}

_MONTHS_FR = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
              "juill.", "août", "sept.", "oct.", "nov.", "déc."]


def pretty_date(value: str, lang: str = "en") -> str:
    try:
        d = date.fromisoformat(value)
    except (TypeError, ValueError):
        return value or ""
    if lang == "fr":
        return f"{d.day} {_MONTHS_FR[d.month - 1]} {d.year}"
    return f"{d:%b} {d.day}, {d.year}"


STRINGS = {
    "en": {
        "lang": "en", "pfx": "",
        "skip": "Skip to content", "brand_sub": "WEBSITES · HOME SERVERS · SECURITY",
        "brand_home": "SpencerLab home", "serving": "SERVING FROM THE HOMELAB",
        "ports": "0 INBOUND PORTS",
        "nav_explore": "Explore", "nav_work": "Work",
        "nav_posts": "Posts", "nav_videos": "Videos", "nav_topics": "Topics",
        "nav_projects": "Projects", "nav_services": "Services", "nav_lab": "Lab",
        "nav_about": "About", "search_posts": "Search posts", "search_ph": "Search posts…",
        "search": "Search", "start_project": "Start a project",
        "switch_label": "Français", "switch_aria": "Passer au français",
        "foot_blurb": "Websites for Haitian businesses and the diaspora, home servers in Montréal — and the build logs that prove the work. English · français · kreyòl.",
        "foot_read": "Read", "foot_topics": "Topics", "foot_follow": "Follow",
        "all_posts": "All posts", "haiti_link": "Création de site web — Haïti",
        "live_lab": "Live lab", "hire_me": "Hire me", "privacy": "Privacy",
        "fine": "A working record, not a résumé.", "self_hosted": "Self-hosted",
        "ports_lower": "0 inbound ports",
        "seo_title_default": "SpencerLab — Website builds & home servers | Montréal, Haiti & remote",
        "seo_desc_default": "Website development for Haitian businesses and the diaspora, mini home servers built in Montréal, and build logs from a working homelab.",
        "og_desc_default": "Website development for Haitian businesses and the diaspora; mini home servers in Montréal.",
        # home
        "home_kicker": "Montréal · Haiti · remote — English, français, kreyòl",
        "home_h1a": "Websites and home servers,", "home_h1b": "built and run by one engineer.",
        "home_sub": "Website development for Haitian businesses and the diaspora, mini home servers built in person in Montréal — proven by live products like Kay Ayiti and ShipItAyiti, and documented in the build logs below.",
        "stat_writeups": "Published write-ups", "stat_topics": "Topics covered",
        "stat_uptime": "Host uptime", "stat_ports": "Inbound ports open",
        "cta_services": "See services & pricing", "cta_work": "View the work",
        "cta_videos": "Watch videos",
        "console_intro_a": "SpencerLab shell — a guided tour of this site.",
        "console_intro_b": "Type", "console_intro_c": "to list commands.",
        "console_ph": "Type a command…",
        "console_noscript": "The console needs JavaScript. Everything it shows is also on the pages linked above.",
        "shortcuts": "Shortcuts:",
        "sec_services": "Services",
        "sec_services_sub": "Built in the lab, for you — hire me for a home server or a website.",
        "all_services": "All services →",
        "home_svc1_name": "Mini home servers",
        "home_svc1_price": "$500–$1,500 CAD · Montréal, in person",
        "home_svc1": "Proxmox on a mini PC or mini rack — file storage, media, backups, game servers. Installed, secured, handed over with a walkthrough.",
        "home_svc2_name": "Website builds",
        "home_svc2_price": "$1,000–$5,000 CAD · Remote",
        "home_svc2": "Landing pages to full business sites, built remotely for clients in Montréal, Haiti and the diaspora — in English, French or Haitian Creole.",
        "sec_telemetry": "Live lab telemetry",
        "sec_telemetry_sub": "Real numbers from the homelab node serving this page, judged by the same HA agents that run in Aegis CloudOps.",
        "lab_status": "Lab status →",
        "sec_latest": "Latest", "sec_latest_sub": "The newest write-up off the bench.",
        "view_all": "View all →",
        "sec_building": "Now building",
        "sec_building_sub": "Projects in progress, with build logs updated as they move.",
        "sec_recent": "Recent posts",
        "sec_recent_sub": "Builds, repairs, pentests and assessments, newest first.",
        "archive": "Archive →",
        "sec_videos": "Videos",
        "sec_videos_sub": "Build logs and walkthroughs on camera, self-hosted.",
        "all_videos": "All videos →",
        "videos_empty_a": "The vlog is coming.",
        "videos_empty_b": "Build logs and walkthroughs on camera will be posted here as they're recorded.",
        "sec_activity": "Activity",
        "sec_activity_sub": "Publishes, build-log updates, deploys and agent verdicts.",
        "full_log": "Full log →",
        "sec_topics": "Browse by topic",
        "sec_topics_sub": "Build it, fix it, break it, judge it, run it.",
        "all_topics": "All topics →",
        "posts_n": "posts", "post_n": "post",
        "who_h": "Who writes this?",
        "who_p": "A security- and infrastructure-focused engineer documenting a homelab in public.",
        "who_btn": "About & projects →",
        # listing / topics / search / 404
        "filter_topic": "Filter by topic", "all": "All", "nothing_yet": "Nothing here yet.",
        "topics_h1": "Build it, fix it, break it, judge it, run it.",
        "topics_sub": "Every post sits in one of five disciplines — the full lifecycle of a real system.",
        "search_h1": "Search the journal", "results_for": "Results for",
        "search_ph2": "Try “nmap”, “tunnel” or “active directory”",
        "result_n": "result", "results_n": "results",
        "no_match_a": "Nothing matched", "no_match_b": "Try fewer or different words, or",
        "browse_topic": "browse by topic",
        "notfound_title": "Not found", "notfound_h1": "That page doesn't exist.",
        "notfound_p": "It may have moved, or the link is mistyped. Try",
        "searching": "searching", "notfound_p2": ", or start with something recent:",
        # post
        "build_log": "Build log", "on_this_page": "On this page",
        "copy_link": "Copy link", "copied": "Copied", "share": "Share",
        "prev": "← Previous", "next": "Next →", "more_posts": "More posts",
        "keep_reading": "Keep reading", "more_in": "More in",
        "video_fallback": "Your browser can't play this video.",
        "download_it": "Download it", "instead": "instead.",
        "read_min": "read", "watch": "watch", "video": "Video",
        "fr_body_note": "",
        # projects
        "proj_kicker": "Projects", "proj_h1": "What's built, running, and in the works.",
        "proj_sub": "Things I've built and keep running. Each one has a write-up here: what it is, how it's put together, and what's still open.",
        "read_writeup": "Read the write-up →",
        "mc_not_configured": "status not configured", "mc_online": "online",
        "mc_offline": "offline", "mc_players": "players",
        "mc_bedrock": "phones & consoles",
        "mc_note_a": "About the live status.",
        "mc_note_b": "This site asks the game server for its status over the home network, the same way the Minecraft server list does, for both Java and Bedrock. Only online/offline, the player count, the version and the ping are shown. The server's address and the Crafty panel aren't published.",
        # services
        "svc_kicker": "Services",
        "svc_h1": "Website development & home servers — built in the lab, yours to keep.",
        "svc_intro": "Two things I build for clients, both proven on this site first: mini home servers on the same Proxmox setup that runs the lab, and websites like the ones I've already shipped. Prices are in Canadian dollars, and every job starts with an email — scope and a fixed price are agreed before any work starts.",
        "svc_contact": "Contact", "svc_home": "Home servers", "svc_home_v": "Montréal, in person",
        "svc_web": "Websites", "svc_web_v": "Remote", "svc_hw": "Hardware",
        "svc_hw_v": "At cost, on top of the build price",
        "svc_proof": "Proof — built & written up", "svc_hire": "Hire me —",
        "svc_haiti_h": "For Haitian businesses & the diaspora",
        "svc_haiti_sub": "Websites in English, French or Haitian Creole for businesses in Haiti and Haitian-owned businesses abroad — the same stack behind Kay Ayiti and ShipItAyiti.",
        "svc_haiti_1h": "Built for your customers",
        "svc_haiti_1": "Fast on mobile, clear in your customers' language, with contact and WhatsApp paths that work from Haiti or the diaspora.",
        "svc_haiti_2h": "Proof, not promises",
        "svc_haiti_2": "Kay Ayiti (housing, French-first) and ShipItAyiti (Montréal–Haiti shipping) are live products built and run by the same person you'd hire.",
        "svc_haiti_3h": "Fixed price first",
        "svc_haiti_3": "Scope and a fixed price in Canadian dollars are agreed by email before any work starts — no hourly meter running.",
        "svc_how_h": "How hiring works",
        "svc_how_1h": "1 · Email me",
        "svc_how_1": "Tell me what you need — a home server, a website, or both — and what it's for.",
        "svc_how_2h": "2 · Agree scope & price",
        "svc_how_2": "I'll confirm what's included and a fixed price in CAD before any work starts. Nothing is built until we both agree.",
        "svc_how_3h": "3 · Build & handover",
        "svc_how_3": "The build, installed or shipped live, with a walkthrough — and 30 days of follow-up on the Pro and Business tiers.",
        "svc_ready_h": "Ready to start?",
        "svc_ready_p": "One email is the whole first step — tell me what you need and I'll take it from there.",
        "svc_email_btn": "Email",
        # lab
        "lab_kicker": "Live lab", "lab_h1": "The server behind this page, right now.",
        "lab_sub_a": "Real numbers from the homelab node serving this site, sampled every",
        "lab_sub_b": "seconds — then judged by the same HA agents that run inside",
        "lab_sub_c": "Advisory only: the agents say what they'd recommend; nothing they return is executed.",
        "lab_agents_h": "HA agent sweep", "lab_activity_h": "Activity log",
        "lab_note_a": "What's published, and what isn't.",
        "lab_note_b": "Utilisation, uptime, round-trip time and service state only. No addresses, hostnames, software versions or patch levels — this is a security portfolio, and a public page is the last place to list what an attacker would want to know.",
        "lab_live": "Live · homelab node", "lab_updated": "updated",
        "lab_waiting": "waiting for first sample", "lab_justnow": "just now",
        "lab_memory": "Memory", "lab_disk": "Disk", "lab_up": "up", "lab_down": "down",
        "lab_uptime": "Uptime", "lab_ha": "HA agents",
    },
    "fr": {
        "lang": "fr", "pfx": "/fr",
        "skip": "Aller au contenu", "brand_sub": "SITES WEB · SERVEURS MAISON · SÉCURITÉ",
        "brand_home": "Accueil SpencerLab", "serving": "SERVI DEPUIS LE LABO MAISON",
        "ports": "0 PORT ENTRANT",
        "nav_explore": "Explorer", "nav_work": "Réalisations",
        "nav_posts": "Articles", "nav_videos": "Vidéos", "nav_topics": "Sujets",
        "nav_projects": "Projets", "nav_services": "Services", "nav_lab": "Labo",
        "nav_about": "À propos", "search_posts": "Rechercher des articles",
        "search_ph": "Rechercher…", "search": "Rechercher",
        "start_project": "Démarrer un projet",
        "switch_label": "English", "switch_aria": "Switch to English",
        "foot_blurb": "Sites web pour les entreprises haïtiennes et la diaspora, serveurs maison à Montréal — et les journaux de construction qui prouvent le travail. English · français · kreyòl.",
        "foot_read": "Lire", "foot_topics": "Sujets", "foot_follow": "Suivre",
        "all_posts": "Tous les articles", "haiti_link": "Création de site web — Haïti",
        "live_lab": "Labo en direct", "hire_me": "Me contacter", "privacy": "Confidentialité",
        "fine": "Un registre de travail, pas un CV.", "self_hosted": "Auto-hébergé",
        "ports_lower": "0 port entrant",
        "seo_title_default": "SpencerLab — Création de sites web et serveurs maison | Montréal, Haïti et à distance",
        "seo_desc_default": "Création de site web pour entreprises haïtiennes et la diaspora, mini serveurs maison construits à Montréal, et journaux de construction d'un labo maison en activité.",
        "og_desc_default": "Création de site web pour entreprises haïtiennes et la diaspora; mini serveurs maison à Montréal.",
        "home_kicker": "Montréal · Haïti · à distance — français, English, kreyòl",
        "home_h1a": "Sites web et serveurs maison,", "home_h1b": "construits et exploités par un seul ingénieur.",
        "home_sub": "Création de site web pour les entreprises haïtiennes et la diaspora, mini serveurs maison construits en personne à Montréal — prouvés par des produits en ligne comme Kay Ayiti et ShipItAyiti, et documentés dans les journaux ci-dessous.",
        "stat_writeups": "Articles publiés", "stat_topics": "Sujets couverts",
        "stat_uptime": "Temps de fonctionnement", "stat_ports": "Ports entrants ouverts",
        "cta_services": "Voir les services et les prix", "cta_work": "Voir les projets",
        "cta_videos": "Regarder les vidéos",
        "console_intro_a": "Shell SpencerLab — une visite guidée du site.",
        "console_intro_b": "Tapez", "console_intro_c": "pour la liste des commandes.",
        "console_ph": "Tapez une commande…",
        "console_noscript": "La console nécessite JavaScript. Tout ce qu'elle montre se trouve aussi sur les pages liées ci-dessus.",
        "shortcuts": "Raccourcis :",
        "sec_services": "Services",
        "sec_services_sub": "Construit dans le labo, pour vous — engagez-moi pour un serveur maison ou un site web.",
        "all_services": "Tous les services →",
        "home_svc1_name": "Mini serveurs maison",
        "home_svc1_price": "500 $ à 1 500 $ CAD · Montréal, en personne",
        "home_svc1": "Proxmox sur un mini PC ou un mini rack — stockage de fichiers, médias, sauvegardes, serveurs de jeux. Installé, sécurisé, remis avec une visite guidée.",
        "home_svc2_name": "Création de sites web",
        "home_svc2_price": "1 000 $ à 5 000 $ CAD · À distance",
        "home_svc2": "De la page de présentation au site d'entreprise complet, construit à distance pour des clients à Montréal, en Haïti et dans la diaspora — en français, en anglais ou en créole haïtien.",
        "sec_telemetry": "Télémétrie du labo en direct",
        "sec_telemetry_sub": "Des chiffres réels du nœud qui sert cette page, jugés par les mêmes agents HA que ceux d'Aegis CloudOps.",
        "lab_status": "État du labo →",
        "sec_latest": "Dernier article", "sec_latest_sub": "Le plus récent texte sorti de l'atelier.",
        "view_all": "Tout voir →",
        "sec_building": "En construction",
        "sec_building_sub": "Projets en cours, avec journaux mis à jour au fil de l'avancement.",
        "sec_recent": "Articles récents",
        "sec_recent_sub": "Constructions, réparations, tests d'intrusion et évaluations, du plus récent au plus ancien.",
        "archive": "Archives →",
        "sec_videos": "Vidéos",
        "sec_videos_sub": "Journaux de construction et visites guidées en vidéo, auto-hébergés.",
        "all_videos": "Toutes les vidéos →",
        "videos_empty_a": "Le vlog s'en vient.",
        "videos_empty_b": "Les journaux de construction et visites guidées en vidéo seront publiés ici au fil des enregistrements.",
        "sec_activity": "Activité",
        "sec_activity_sub": "Publications, mises à jour de journaux, déploiements et verdicts des agents.",
        "full_log": "Journal complet →",
        "sec_topics": "Parcourir par sujet",
        "sec_topics_sub": "Construire, réparer, tester, évaluer, exploiter.",
        "all_topics": "Tous les sujets →",
        "posts_n": "articles", "post_n": "article",
        "who_h": "Qui écrit ceci ?",
        "who_p": "Un ingénieur en sécurité et en infrastructure qui documente un labo maison en public.",
        "who_btn": "À propos et projets →",
        "filter_topic": "Filtrer par sujet", "all": "Tout", "nothing_yet": "Rien ici pour l'instant.",
        "topics_h1": "Construire, réparer, tester, évaluer, exploiter.",
        "topics_sub": "Chaque article relève d'une de cinq disciplines — le cycle de vie complet d'un vrai système.",
        "search_h1": "Rechercher dans le journal", "results_for": "Résultats pour",
        "search_ph2": "Essayez « nmap », « tunnel » ou « active directory »",
        "result_n": "résultat", "results_n": "résultats",
        "no_match_a": "Aucun résultat pour", "no_match_b": "Essayez moins de mots, ou",
        "browse_topic": "parcourir par sujet",
        "notfound_title": "Introuvable", "notfound_h1": "Cette page n'existe pas.",
        "notfound_p": "Elle a peut-être déménagé, ou le lien comporte une erreur. Essayez la",
        "searching": "recherche", "notfound_p2": ", ou commencez par un article récent :",
        "build_log": "Journal de construction", "on_this_page": "Sur cette page",
        "copy_link": "Copier le lien", "copied": "Copié", "share": "Partager",
        "prev": "← Précédent", "next": "Suivant →", "more_posts": "Autres articles",
        "keep_reading": "À lire ensuite", "more_in": "Plus dans",
        "video_fallback": "Votre navigateur ne peut pas lire cette vidéo.",
        "download_it": "Téléchargez-la", "instead": "à la place.",
        "read_min": "de lecture", "watch": "à regarder", "video": "Vidéo",
        "fr_body_note": "Résumé en français — le texte complet de cet article est pour l'instant en anglais.",
        "proj_kicker": "Projets", "proj_h1": "Ce qui est construit, en ligne et en chantier.",
        "proj_sub": "Des choses que j'ai construites et que je continue d'exploiter. Chacune a son article ici : ce que c'est, comment c'est assemblé et ce qui reste ouvert.",
        "read_writeup": "Lire l'article →",
        "mc_not_configured": "état non configuré", "mc_online": "en ligne",
        "mc_offline": "hors ligne", "mc_players": "joueurs",
        "mc_bedrock": "téléphones et consoles",
        "mc_note_a": "À propos de l'état en direct.",
        "mc_note_b": "Ce site demande son état au serveur de jeu sur le réseau maison, comme le fait la liste des serveurs Minecraft, pour Java et Bedrock. Seuls l'état en ligne/hors ligne, le nombre de joueurs, la version et le ping sont affichés. L'adresse du serveur et le panneau Crafty ne sont pas publiés.",
        "svc_kicker": "Services",
        "svc_h1": "Création de sites web et serveurs maison — construits dans le labo, à vous pour de bon.",
        "svc_intro": "Deux choses que je construis pour des clients, toutes deux prouvées d'abord sur ce site : des mini serveurs maison sur la même installation Proxmox que le labo, et des sites web comme ceux déjà livrés. Les prix sont en dollars canadiens, et chaque mandat commence par un courriel — la portée et un prix fixe sont convenus avant tout travail.",
        "svc_contact": "Contact", "svc_home": "Serveurs maison", "svc_home_v": "Montréal, en personne",
        "svc_web": "Sites web", "svc_web_v": "À distance", "svc_hw": "Matériel",
        "svc_hw_v": "Au coûtant, en plus du prix de construction",
        "svc_proof": "Preuves — construit et documenté", "svc_hire": "Me contacter —",
        "svc_haiti_h": "Pour les entreprises haïtiennes et la diaspora",
        "svc_haiti_sub": "Sites web en français, en anglais ou en créole haïtien pour les entreprises en Haïti et les entreprises haïtiennes à l'étranger — la même plateforme que Kay Ayiti et ShipItAyiti.",
        "svc_haiti_1h": "Pensé pour vos clients",
        "svc_haiti_1": "Rapide sur mobile, clair dans la langue de vos clients, avec des chemins de contact et WhatsApp qui fonctionnent depuis Haïti ou la diaspora.",
        "svc_haiti_2h": "Des preuves, pas des promesses",
        "svc_haiti_2": "Kay Ayiti (logement, français d'abord) et ShipItAyiti (expédition Montréal–Haïti) sont des produits en ligne construits et exploités par la personne que vous engageriez.",
        "svc_haiti_3h": "Prix fixe d'abord",
        "svc_haiti_3": "La portée et un prix fixe en dollars canadiens sont convenus par courriel avant tout travail — aucun compteur horaire.",
        "svc_how_h": "Comment ça fonctionne",
        "svc_how_1h": "1 · Écrivez-moi",
        "svc_how_1": "Dites-moi ce qu'il vous faut — un serveur maison, un site web ou les deux — et à quoi ça servira.",
        "svc_how_2h": "2 · Portée et prix convenus",
        "svc_how_2": "Je confirme ce qui est inclus et un prix fixe en dollars canadiens avant tout travail. Rien n'est construit avant notre accord.",
        "svc_how_3h": "3 · Construction et remise",
        "svc_how_3": "La construction, installée ou mise en ligne, avec une visite guidée — et 30 jours de suivi sur les forfaits Pro et Entreprise.",
        "svc_ready_h": "Prêt à commencer ?",
        "svc_ready_p": "Un courriel suffit pour la première étape — dites-moi ce qu'il vous faut et je m'occupe du reste.",
        "svc_email_btn": "Écrire à",
        "lab_kicker": "Labo en direct", "lab_h1": "Le serveur derrière cette page, en ce moment.",
        "lab_sub_a": "Des chiffres réels du nœud qui sert ce site, échantillonnés toutes les",
        "lab_sub_b": "secondes — puis jugés par les mêmes agents HA que ceux d'",
        "lab_sub_c": "À titre consultatif seulement : les agents disent ce qu'ils recommanderaient; rien de ce qu'ils retournent n'est exécuté.",
        "lab_agents_h": "Balayage des agents HA", "lab_activity_h": "Journal d'activité",
        "lab_note_a": "Ce qui est publié, et ce qui ne l'est pas.",
        "lab_note_b": "Utilisation, temps de fonctionnement, temps aller-retour et état des services seulement. Aucune adresse, aucun nom d'hôte, aucune version ni niveau de correctif — c'est un portfolio de sécurité, et une page publique est le dernier endroit où lister ce qu'un attaquant voudrait savoir.",
        "lab_live": "En direct · nœud du labo", "lab_updated": "mis à jour",
        "lab_waiting": "en attente du premier échantillon", "lab_justnow": "à l'instant",
        "lab_memory": "Mémoire", "lab_disk": "Disque", "lab_up": "en ligne", "lab_down": "hors ligne",
        "lab_uptime": "Fonctionnement", "lab_ha": "Agents HA",
    },
}

SERVICES_FR = [
    {
        "id": "home-servers", "name": "Mini serveurs maison",
        "tag": "Local · Montréal, en personne", "range": "500 $ à 1 500 $ CAD", "icon": "hammer",
        "blurb": "Un petit serveur qui vit chez vous et fait un vrai travail — stockage de fichiers, médias, sauvegardes, blocage de publicités, serveur de jeux — installé, sécurisé et remis avec une visite guidée. Construit sur la même installation Proxmox que le labo de ce site.",
        "note": "Le matériel est au coûtant, en plus du prix de construction — vous l'achetez, ou je m'en occupe pour vous.",
        "subject": "Construction d'un mini serveur maison",
        "tiers": [
            {"name": "Essentiel", "price": "à partir de 500 $", "items": [
                "Mini PC ou machine réutilisée, Proxmox VE installé",
                "1 ou 2 VM ou conteneurs (fichiers / médias / Pi-hole)",
                "Sauvegardes configurées",
                "Accès à distance sécurisé (Cloudflare Tunnel ou ZeroTier)",
                "Visite guidée de remise",
            ]},
            {"name": "Pro", "price": "jusqu'à 1 500 $", "items": [
                "Tout l'Essentiel",
                "Stockage NAS configuré",
                "Serveur Minecraft ou de jeux",
                "Surveillance et alertes",
                "30 jours de suivi inclus",
            ]},
        ],
        "proof": [
            {"t": "Plan du labo Proxmox et GNS3", "u": "/fr/built/proxmox-gns3-homelab-implementation-plan"},
            {"t": "Un troisième hôte Proxmox", "u": "/fr/built/proxmox-third-host"},
            {"t": "Sauvegardes nocturnes vers la Time Capsule", "u": "/fr/administered/homelab-backups-time-capsule"},
            {"t": "Serveur Minecraft avec Crafty", "u": "/fr/administered/minecraft-server-crafty"},
        ],
    },
    {
        "id": "websites", "name": "Création de sites web",
        "tag": "À distance", "range": "1 000 $ à 5 000 $ CAD", "icon": "grid",
        "blurb": "Un site rapide et adapté au mobile, construit et livré par les mêmes mains que Road to CISSP, Kay Ayiti et ShipItAyiti — pour des clients à Montréal, en Haïti et dans la diaspora, de la page unique au site d'entreprise complet.",
        "note": "Le prix dépend de la complexité — une page de présentation commence à 1 000 $, un site d'entreprise complet va jusqu'à 5 000 $. La portée et un prix fixe sont convenus avant tout travail.",
        "subject": "Création de site web",
        "tiers": [
            {"name": "Page de présentation", "price": "à partir de 1 000 $", "items": [
                "Site d'une page, textes et design",
                "Formulaire de contact",
                "Hébergé et en ligne",
                "Adapté au mobile",
            ]},
            {"name": "Site d'entreprise", "price": "jusqu'à 5 000 $", "items": [
                "Tout la Page de présentation",
                "Site multipage",
                "Blogue ou catalogue",
                "SEO de base",
                "Statistiques de visite",
                "30 jours de corrections incluses",
            ]},
        ],
        "proof": [
            {"t": "Road to CISSP — l'article de construction", "u": "/fr/built/road-to-cissp"},
            {"t": "road2cissp.com — en ligne", "u": "https://road2cissp.com"},
            {"t": "kayayiti.app — en ligne", "u": "https://kayayiti.app"},
            {"t": "farelune.com — en ligne", "u": "https://farelune.com"},
        ],
    },
]

PROJECT_FR = {
    "shipitayiti": {"kind": "Logistique · Plateforme",
        "image_alt": "Logo ShipItAyiti : le mot-symbole ShipItAyiti avec un colis",
        "blurb": "Expédition Montréal → Haïti pour boîtes et barils, en français, en anglais et en créole haïtien : réservation par portail, cueillette et suivi public pour les clients, et un arrière-boutique logistique — réception, consolidation, remise contrôlée par balayage — derrière le comptoir. Déployé en décembre 2026.",
        "tags": ["FR · EN · HT", "Réservation", "Suivi", "Entrepôt"]},
    "road-to-cissp": {"kind": "Plateforme d'apprentissage",
        "blurb": "Une plateforme d'étude des fondamentaux des TI jusqu'au CISSP : parcours guidés, cheminements de carrière, tuteur IA et laboratoires interactifs dans les leçons, progression synchronisée au compte. Refonte en décembre 2026, style académie épuré."},
    "kay-ayiti": {"kind": "Logement · Place de marché",
        "blurb": "Annonces de logement gratuites pour Haïti en créole haïtien, en français et en anglais — français par défaut, gratuit pour tout le monde, financé par la publicité plutôt que par des frais d'annonce.",
        "tags": ["HT · FR · EN", "Logement", "Gratuit", "Publicité"]},
    "farelune": {"kind": "Voyage · Affiliation",
        "blurb": "Comparaison de vols en français et en anglais avec guides de destinations : comparez trajets et prix par recherche affiliée, puis réservez chez le fournisseur.",
        "tags": ["FR · EN", "Vols", "Guides de destinations"]},
    "zaka-3d": {"kind": "AI Creative Workspace · Studio 3D",
        "image_alt": "Logo Zaka 3D",
        "blurb": "L'AI Creative Workspace — un studio de personnages 3D dans le navigateur : éclairage de studio, pose articulation par articulation ou depuis une photo (MediaPipe, sur l'appareil), import de personnages GLB/VRM, visages et expressions, animation par images-clés, export image/vidéo/GLB/STL. Aucun compte, aucun backend.",
        "tags": ["3D", "Three.js", "WebGL", "Animation"]},
    "project-zero": {"name": "Project Zero", "kind": "Jeu · En développement",
        "image_alt": "Image clé de Project Zero : un robot blanc sur une rue néon mouillée de la ville robotique NEXUS-01, la nuit",
        "blurb": "Un jeu Roblox gratuit en monde ouvert, dans une ville de robots : emplois, missions, conduite, boucle de secours et système d'objectifs. Construit avec Rojo et Luau sous tests automatisés; en test privé, pas encore de lien public.",
        "tags": ["Roblox", "Luau", "Rojo", "Monde ouvert"]},
    "anima": {"kind": "Jeu · En développement",
        "blurb": "Un jeu narratif en monde ouvert dont le trait distinctif est le Témoin : le monde remarque ce que vous faites et l'histoire répond. Construit par une petite équipe travaillant avec des agents IA.",
        "tags": ["Narratif", "Monde ouvert", "Agents IA"]},
    "ventoryn": {"kind": "Agents IA · En développement",
        "blurb": "Une plateforme d'agents IA qui rédige des corrections et du contenu de sites web pour approbation humaine : les agents proposent, les gens décident, rien n'est publié sans approbation. Refonte de marque en attente.",
        "tags": ["Agents IA", "Humain dans la boucle", "Sites web"]},
    "s-r-spady": {"kind": "Site personnel",
        "blurb": "Un site personnel à vie, construit comme un musée numérique — des pièces et des expositions pour l'œuvre d'une vie, conçu pour s'accumuler pendant des décennies. Construit en novembre 2026; pas encore public.",
        "tags": ["Site personnel", "Archives", "Musée numérique"]},
    "proofflow": {"kind": "Logistique · En développement",
        "blurb": "Preuve de livraison et suivi de flotte : preuves capturées à la remise, jointes à l'expédition, avec une vue en direct de la flotte. En développement.",
        "tags": ["Preuve de livraison", "Suivi de flotte", "Logistique"]},
    "aegis-cloudops": {"kind": "Nuage · SaaS",
        "blurb": "Opérations infonuagiques assistées par IA : santé en direct, anomalies de coûts et constats de sécurité, avec corrections consenties. Nouveauté : une évaluation de préparation à la migration infonuagique. La production roule maintenant dans ce labo derrière un tunnel Cloudflare."},
    "fishing-rod-terminal": {"kind": "SaaS · Données",
        "blurb": "Un terminal d'intelligence de marché : signaux en direct, biais par actif, notation de cycles macro et analytique de scénarios. Il partage le backend d'Aegis, donc il a déménagé dans le labo aussi."},
    "domainfolio": {"kind": "Projet parallèle",
        "blurb": "Une application auto-hébergée qui sert une page « à vendre » pour chaque domaine que je possède, routée sur l'en-tête Host, avec boîte d'offres et statistiques par domaine — et une place de marché en développement."},
    "proxmox-third-node": {"name": "Un troisième hôte Proxmox", "kind": "Labo maison",
        "blurb": "Une troisième machine sous Proxmox VE comme hôte autonome, séparée du cluster à deux nœuds. Elle héberge le serveur Minecraft et, depuis la Grande Migration, la production d'Aegis et de Fishing Rod, sauvegardée chaque nuit vers la Time Capsule."},
    "minecraft": {"name": "Serveur Minecraft", "kind": "Auto-hébergé",
        "blurb": "Un serveur Paper sur sa propre VM, géré par Crafty Controller. Geyser permet aux téléphones et consoles (Bedrock) de rejoindre le même monde que les joueurs Java."},
}

ENTRY_FR = {
    "active-directory-domain-services": ("Services de domaine Active Directory",
        "Construction d'un labo AD DS minimal dans VirtualBox : un Windows Server à IP statique promu contrôleur de domaine pour adlab.com, DNS sur le contrôleur et clients joints au domaine — avec les avertissements DNS et de synchronisation d'horloge laissés ouverts pour suivi."),
    "aegis-managed-vps": ("Aegis Managed VPS — construit en public",
        "Un service de VPS géré, Linux d'abord et automatisation d'abord, en conception. Bientôt — les essais et erreurs de sa construction seront documentés et publiés ici via Fieldnote au fil du travail."),
    "aegis-market-readiness-review": ("Revue de préparation au marché : cinq failles de facturation et d'inscription dans mon propre SaaS",
        "Une revue pré-lancement d'Aegis CloudOps et de Fishing Rod Terminal a révélé que l'inscription pouvait joindre n'importe quel locataire ou choisir un forfait payant, que le paiement accordait des forfaits gratuitement sans Stripe, que le paiement à l'usage débloquait des fonctions payantes sans carte, et que deux produits pouvaient facturer les prix l'un de l'autre. Les cinq failles ont été corrigées et vérifiées en ligne. Aucune n'avait été utilisée."),
    "aegis-migration-readiness": ("Préparation à la migration infonuagique : une évaluation 6R dans Aegis",
        "Une nouvelle fonction d'Aegis : téléversez un inventaire de serveurs, ou lancez un script de découverte Proxmox en lecture seule, et obtenez une décision 6R par charge de travail, une vérification de fin de support, un dimensionnement AWS au prix courant, un score de préparation et des vagues de migration regroupées par dépendances. Son premier vrai test : l'hôte Proxmox qui venait de sortir la production du nuage."),
    "anima": ("Anima : un jeu narratif en monde ouvert, construit par une petite équipe et des agents IA",
        "Un jeu narratif en monde ouvert en développement. Son trait distinctif : le système du Témoin. Construit par une petite équipe travaillant avec des agents IA. Pas encore de lien public."),
    "authenticated-security-assessment-winserv": ("Évaluation de sécurité authentifiée — WinServ",
        "Une évaluation en hypothèse de compromission de WinServ, un serveur de fichiers Windows Server 2025 sur LabNet. Le contrôle d'accès des partages départementaux a tenu — mais WinRM exposé plus un identifiant admin valide donnaient le contrôle à distance complet du serveur. 1 constat critique, 2 moyens."),
    "domainfolio": ("Domainfolio : une application, une page de vente pour chaque domaine",
        "domainfolio.site : un portfolio de domaines auto-hébergé — chaque domaine pointe vers une application Next.js qui lit l'en-tête Host et affiche la page « à vendre » de ce domaine, avec boîte d'offres, statistiques de visite par domaine et conditions de location avec option d'achat. Une place de marché est en développement."),
    "farelune": ("Farelune : comparaison de vols et guides de destinations, FR/EN",
        "farelune.com : comparaison de vols en français et en anglais, guides de destinations et recherche de vols affiliée — comparez trajets et prix, puis réservez chez le fournisseur."),
    "going-live-cloudflare-tunnel": ("Mise en ligne via Cloudflare Tunnel",
        "Chaque commande, étape manuelle et leçon de la mise en ligne de spencerlab.tech en HTTPS — y compris la découverte que le fournisseur rendait la redirection de ports physiquement impossible, et le tunnel qui a tout réglé."),
    "homelab-backups-time-capsule": ("Chaque VM, chaque nuit : sauvegardes du labo vers la Time Capsule",
        "Sauvegardes vzdump nocturnes sur les trois hôtes Proxmox, poussées vers une Time Capsule sur le réseau local et élaguées à quatre copies par invité. L'élagage n'avait jamais fonctionné : le disque d'un hôte s'est rempli à 98,8 % et chaque sauvegarde y échouait avant que le bogue soit trouvé. La correction a libéré environ 530 Go."),
    "kay-ayiti": ("Kay Ayiti : annonces de logement gratuites pour Haïti, en créole d'abord",
        "kayayiti.app : une plateforme de logement gratuite pour Haïti en créole haïtien, en français et en anglais — français par défaut, gratuite pour tout le monde, financée par la publicité plutôt que par des frais d'annonce."),
    "labnet-internal-assessment-ubuntuserv": ("Évaluation interne LabNet — UbuntuServ",
        "Une évaluation interne autorisée d'UbuntuServ (10.x.x.3) sur le segment isolé LabNet, pour déterminer si l'hôte pouvait être compromis par un attaquant déjà positionné sur le réseau interne."),
    "minecraft-server-crafty": ("Un serveur Minecraft auto-hébergé, géré avec Crafty",
        "Un serveur Minecraft Paper sur sa propre VM du troisième hôte Proxmox, géré par Crafty Controller, avec Geyser pour que téléphones et consoles rejoignent le monde Java. Le panneau reste sur le réseau local, et ce site affiche l'état du serveur en direct sans rien exposer de nouveau."),
    "project-zero": ("Project Zero : un jeu de ville robotique en monde ouvert, en développement",
        "Un jeu Roblox gratuit en monde ouvert, en développement, dans une ville de robots : emplois, missions, conduite, boucle de secours et système d'objectifs. Construit avec Rojo et Luau, couvert par des tests automatisés, en test privé."),
    "proofflow": ("ProofFlow : preuve de livraison et suivi de flotte, en développement",
        "ProofFlow est un produit de preuve de livraison et de suivi de flotte en développement : confirmez les livraisons avec des preuves, et sachez où se trouve la flotte. Pas encore de lien public."),
    "proxmox-gns3-homelab-implementation-plan": ("Plan de mise en œuvre du labo Proxmox et GNS3",
        "Plan de construction et d'exploitation d'un cluster Proxmox VE à deux nœuds avec simulation réseau GNS3 et poste de travail de sécurité sous Windows."),
    "proxmox-third-host": ("Un troisième hôte Proxmox, hors du cluster",
        "Une troisième machine sous Proxmox VE comme hôte autonome, à côté du cluster à deux nœuds plutôt que dedans. Elle a commencé avec le serveur Minecraft et héberge maintenant aussi la production d'Aegis CloudOps et de Fishing Rod Terminal, avec ordre de démarrage production d'abord et sauvegardes nocturnes vers la Time Capsule."),
    "road-to-cissp": ("Road to CISSP : construire une plateforme d'étude, des fondamentaux au CISSP",
        "road2cissp.com : une plateforme d'étude des fondamentaux des TI jusqu'au CISSP — parcours guidés, tuteur IA, laboratoires interactifs dans les leçons et progression synchronisée. Refonte en décembre 2026, style académie épuré; l'interface est sur Vercel et le backend FastAPI roule dans ce labo derrière son propre tunnel Cloudflare."),
    "s-r-spady": ("S. R. Spady : un site personnel à vie, construit comme un musée numérique",
        "Un site personnel conçu comme un musée numérique — un foyer à vie pour le travail, les projets et les archives, construit en novembre 2026. Pas encore public, donc pas de lien."),
    "shipitayiti": ("ShipItAyiti : expédition Montréal → Haïti, réservée et suivie en ligne",
        "shipitayiti.com : réservez, payez et suivez boîtes et barils de Montréal vers Haïti en français, en anglais et en créole haïtien — réservation par portail, cueillette, suivi public, cueillette à l'entrepôt en Haïti et arrière-boutique logistique pour la réception, la consolidation et la remise contrôlée par balayage. Déployé en décembre 2026."),
    "zaka-3d": ("Zaka 3D — l'AI Creative Workspace : un studio de personnages 3D dans le navigateur",
        "Zaka 3D est l'AI Creative Workspace : un studio de personnages 3D dans le navigateur — éclairez un mannequin comme un photographe de studio, posez-le articulation par articulation ou depuis une photo, importez des personnages GLB/VRM, réglez visages et expressions, animez sur une ligne de temps, exportez images, vidéo, GLB et STL. Aucun compte, aucun backend; la pose depuis une photo roule sur l'appareil."),
    "the-great-migration": ("La Grande Migration : la production d'Aegis rentre à la maison",
        "L'API de production derrière Aegis CloudOps et Fishing Rod Terminal a quitté un droplet DigitalOcean pour une VM de ce labo, derrière son propre tunnel Cloudflare. Le déménagement, une API Kubernetes exposée trouvée sur la nouvelle machine, une panne, et les affirmations qu'il a fallu corriger ensuite."),
    "the-real-life-atm": ("Le guichet automatique grandeur nature — mon backend, l'interface de Claude Code",
        "Un guichet automatique à trois banques en Python : j'ai écrit le backend bancaire orienté objet, Claude Code a construit la machine d'arcade Pygame par-dessus — et le même jeu roule maintenant dans votre navigateur, compilé en WebAssembly."),
    "ventoryn": ("Ventoryn : des agents IA qui rédigent la correction, des humains qui l'approuvent",
        "Une plateforme d'agents IA qui rédige des corrections et du contenu de sites web pour approbation humaine — les agents proposent, les gens décident. En développement; une refonte de marque est en attente, donc pas encore d'URL publique."),
}


def strings(lang: str) -> dict:
    return STRINGS["fr" if lang == "fr" else "en"]


def localize_topics(topics: list[dict], lang: str) -> list[dict]:
    if lang != "fr":
        return topics
    out = []
    for t in topics:
        fr = CATEGORY_FR.get(t["slug"], {})
        out.append({**t, **fr})
    return out


def localize_entry(entry: dict, lang: str) -> dict:
    """A view of an entry in `lang`: translated title/summary/category/URL/date,
    and the French body when one exists (entry['body_fr'])."""
    e = dict(entry)
    e["date_label"] = pretty_date(e.get("date", ""), lang)
    e["updates"] = [{**u, "date_label": pretty_date(u.get("date", ""), lang)}
                    for u in entry.get("updates", [])]
    if lang != "fr":
        e["body_lang"] = "en"
        return e
    title, summary = ENTRY_FR.get(e["slug"], (e["title"], e["summary"]))
    e["title"], e["summary"] = title, summary
    e["category_name"] = CATEGORY_FR.get(e["category"], {}).get("name", e["category_name"])
    e["url"] = "/fr" + entry["url"]
    if entry.get("body_fr"):
        e["body"] = entry["body_fr"]
        e["toc"] = entry.get("toc_fr") or []
        e["body_lang"] = "fr"
    else:
        e["body_lang"] = "en"   # summary-level translation; template shows the note
    return e


def localize_entries(entries: list[dict], lang: str) -> list[dict]:
    return [localize_entry(e, lang) for e in entries]


def localize_project(project: dict, lang: str) -> dict:
    p = copy.deepcopy(project)
    if lang == "fr":
        p.update(PROJECT_FR.get(p["slug"], {}))
    return p


def services_for(lang: str, services_en: list[dict]) -> list[dict]:
    return copy.deepcopy(SERVICES_FR) if lang == "fr" else services_en
