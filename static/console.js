/* The home-page console: a small command shell over the site's own content. Post and topic
   lists come from the server-rendered #console-data blob; `lab` reads /api/lab live. Every
   line is built with DOM nodes (never innerHTML), so typed input is only ever text.
   Language: the blob carries lang ("en"/"fr") and prefix ("" or "/fr"); command names are
   unchanged, user-facing strings localise, and internal page links take the prefix.
   Post/topic/service names, tags, ranges and prices come from the blob, already localised
   by the server. API endpoints (/api/...) are never prefixed. */
(function () {
  var root = document.querySelector('[data-console]');
  if (!root) return;
  var body = root.querySelector('[data-console-body]');
  var hist = root.querySelector('[data-console-history]');
  var input = root.querySelector('[data-console-input]');
  var data = {};
  try { data = JSON.parse(document.getElementById('console-data').textContent); } catch (e) {}
  var posts = data.posts || [], topics = data.topics || [], services = data.services || [];
  var lang = data.lang === 'fr' ? 'fr' : 'en';
  var prefix = typeof data.prefix === 'string' ? data.prefix.replace(/\/+$/, '')
    : (lang === 'fr' ? '/fr' : '');
  function url(path) { return prefix + path; }
  /* Prefix a server-supplied internal URL unless it already carries the prefix. */
  function local(u) {
    if (!u || !prefix || u.charAt(0) !== '/') return u;
    if (u === prefix || u.indexOf(prefix + '/') === 0 || u.indexOf(prefix + '#') === 0) return u;
    return prefix + u;
  }
  var past = [], at = 0;

  /* A line is a string or an array of parts: "text" | {t, cls} | {t, href}. */
  function part(p) {
    if (typeof p === 'string') return document.createTextNode(p);
    var el = document.createElement(p.href ? 'a' : 'span');
    if (p.href) el.href = p.href;
    if (p.cls) el.className = p.cls;
    el.textContent = p.t;
    return el;
  }
  function print(lines) {
    var out = document.createElement('div');
    out.className = 'out';
    lines.forEach(function (ln, i) {
      if (i) out.appendChild(document.createTextNode('\n'));
      (Array.isArray(ln) ? ln : [ln]).forEach(function (p) { out.appendChild(part(p)); });
    });
    hist.appendChild(out);
    body.scrollTop = body.scrollHeight;
    return out;
  }
  function echo(cmd) {
    var row = document.createElement('div');
    row.className = 'echo';
    row.appendChild(part({ t: 'spencer@lab:~$', cls: 'prompt' }));
    row.appendChild(part({ t: cmd, cls: 'cmd' }));
    hist.appendChild(row);
  }
  function pad(s, n) { s = String(s); while (s.length < n) s += ' '; return s; }
  function hl(t) { return { t: t, cls: 'hl' }; }
  function dim(t) { return { t: t, cls: 'dim' }; }

  var T = lang === 'fr' ? {
    available: 'Commandes disponibles :',
    whoLine: 'spencer — ingénieur en sécurité et infrastructure, qui documente un homelab en public.',
    focus: 'AXES', focusVal: 'cybersécurité · réseaux · cloud · SaaS',
    work: 'TRAVAIL', workVal: 'journaux de construction, rapports de pentest et d’évaluation, réparations, administration',
    hosting: 'HÉBERGEMENT', hostingVal: 'VM homelab · FastAPI · Cloudflare Tunnel · 0 port entrant',
    more: 'PLUS',
    nothingPublished: 'Rien de publié pour le moment.',
    typeOpen: 'Tapez ', toRead: ' pour en lire un, ou voir ',
    allPosts: function (n) { return 'les ' + n + ' articles'; },
    openErr: function (a) { return 'open : aucun article ' + a + ' — lancez posts pour la liste.'; },
    missingNumber: '(numéro manquant)', opening: 'Ouverture de ',
    postWord: function (k) { return k + (k === 1 ? ' article' : ' articles'); },
    fetchingLab: 'récupération de /api/lab …',
    cpu: 'CPU', memory: 'MÉMOIRE', disk: 'DISQUE', edge: 'EDGE',
    uptime: 'EN SERVICE', agents: 'AGENTS', fullView: 'Vue complète : ',
    up: 'actif', down: 'inactif', na: 'n.d.', offline: 'hors ligne',
    sweepPending: 'premier balayage en attente',
    flagged: function (a, n) { return a + ' sur ' + n + ' signalés (consultatif)'; },
    nominal: function (n) { return n + '/' + n + ' conformes'; },
    dayUnit: 'j', labErr: 'lab : télémétrie indisponible pour le moment.',
    cloud: 'CLOUD', infra: 'INFRA', network: 'RÉSEAU', security: 'SÉCURITÉ', code: 'CODE',
    servicesAt: 'Les services sont listés à ', pricesCad: ' · prix en CAD',
    typePrice: 'Tapez ', priceTiers: ' pour les paliers, ou ', hireTouch: ' pour me contacter.',
    priceErr: function (a) { return 'price : aucun service ' + a + ' — essayez price servers ou price websites.'; },
    fullDetails: 'Détails complets : ',
    email: 'COURRIEL', servicesLabel: 'SERVICES', about: 'À PROPOS',
    hireNote: 'Dites-moi ce qu’il vous faut — serveur domestique ou site web — et je confirmerai la portée et un prix fixe avant le début des travaux.',
    searchErr: 'search : donnez-lui quelque chose à chercher, p. ex. search nmap',
    searching: 'Recherche de ',
    cmdNotFound: function (n) { return 'commande introuvable : ' + n; },
    typeHelp: ['Tapez ', ' pour la liste des commandes.'],
    unlockUsage: 'unlock : usage — unlock <jeton de stats>',
    checkingToken: 'vérification du jeton …', unlocked: 'déverrouillé',
    unlockedNote: ' pour cet onglet. Essayez ', orWord: ' ou ',
    lockedDone: 'Verrouillé. Le jeton de stats est oublié dans cet onglet.',
    nothingRunning: 'Rien n’est en cours.', stopped: 'Suivi arrêté.',
    visitorsLocked: 'visitors : verrouillé.', visitorsLockedNote: ' Lancez ',
    visitorsLockedTail: ' avec le jeton de stats, ou ouvrez ',
    fetchingVisitors: 'récupération de /api/visitors …',
    visitorsHead: 'VISITEURS',
    lastRange: function (d) { return d === 1 ? ' · dernières 24 heures' : ' · ' + d + ' derniers jours'; },
    views: 'VUES', unique: 'UNIQUES', bots: 'ROBOTS', country: 'PAYS', cities: 'VILLES', from: 'SOURCE',
    recent: 'RÉCENT (humains ; robots masqués)', noHumans: '  aucune visite humaine dans cette période',
    fullDashboard: 'Tableau de bord complet : ', unknown: 'inconnu', unknownPlace: 'lieu inconnu',
    alreadyWatching: 'Suivi déjà en cours. Tapez ', toEnd: ' pour arrêter.',
    liveNote: ' · les nouvelles visites apparaissent ici en direct (robots masqués). Tapez ',
    activeNow: 'actifs en ce moment : ', person: 'personne', people: 'personnes',
    tokenRefused: 'jeton refusé.',
    statsOff: 'stats désactivées sur le serveur (HUB_STATS_TOKEN non défini).',
    serverAnswered: function (c) { return 'le serveur a répondu ' + c + '.'; },
    ago: function (v, u) { return 'il y a ' + v + ' ' + u; }
  } : {
    available: 'Available commands:',
    whoLine: 'spencer — security & infrastructure engineer, documenting a homelab in public.',
    focus: 'FOCUS', focusVal: 'cybersecurity · networking · cloud · SaaS',
    work: 'WORK', workVal: 'build logs, pentest & assessment reports, repairs, admin',
    hosting: 'HOSTING', hostingVal: 'homelab VM · FastAPI · Cloudflare Tunnel · 0 inbound ports',
    more: 'MORE',
    nothingPublished: 'Nothing published yet.',
    typeOpen: 'Type ', toRead: ' to read one, or see ',
    allPosts: function (n) { return 'all ' + n + ' posts'; },
    openErr: function (a) { return 'open: no post ' + a + ' — run posts for the list.'; },
    missingNumber: '(missing number)', opening: 'Opening ',
    postWord: function (k) { return k + ' post' + (k === 1 ? '' : 's'); },
    fetchingLab: 'fetching /api/lab …',
    cpu: 'CPU', memory: 'MEMORY', disk: 'DISK', edge: 'EDGE',
    uptime: 'UPTIME', agents: 'AGENTS', fullView: 'Full view: ',
    up: 'up', down: 'down', na: 'n/a', offline: 'offline',
    sweepPending: 'first sweep pending',
    flagged: function (a, n) { return a + ' of ' + n + ' flagged (advisory)'; },
    nominal: function (n) { return n + '/' + n + ' nominal'; },
    dayUnit: 'd', labErr: 'lab: telemetry unavailable right now.',
    cloud: 'CLOUD', infra: 'INFRA', network: 'NETWORK', security: 'SECURITY', code: 'CODE',
    servicesAt: 'Services are listed at ', pricesCad: ' · prices in CAD',
    typePrice: 'Type ', priceTiers: ' for the tiers, or ', hireTouch: ' to get in touch.',
    priceErr: function (a) { return 'price: no service ' + a + ' — try price servers or price websites.'; },
    fullDetails: 'Full details: ',
    email: 'EMAIL', servicesLabel: 'SERVICES', about: 'ABOUT',
    hireNote: 'Tell me what you need — home server or website — and I will confirm scope and a fixed price before any work starts.',
    searchErr: 'search: give it something to look for, e.g. search nmap',
    searching: 'Searching for ',
    cmdNotFound: function (n) { return 'command not found: ' + n; },
    typeHelp: ['Type ', ' for the command list.'],
    unlockUsage: 'unlock: usage — unlock <stats token>',
    checkingToken: 'checking token …', unlocked: 'unlocked',
    unlockedNote: ' for this tab. Try ', orWord: ' or ',
    lockedDone: 'Locked. The stats token is forgotten in this tab.',
    nothingRunning: 'Nothing is running.', stopped: 'Stopped watching.',
    visitorsLocked: 'visitors: locked.', visitorsLockedNote: ' Run ',
    visitorsLockedTail: ' with the stats token, or open ',
    fetchingVisitors: 'fetching /api/visitors …',
    visitorsHead: 'VISITORS',
    lastRange: function (d) { return ' · last ' + (d === 1 ? '24 hours' : d + ' days'); },
    views: 'VIEWS', unique: 'UNIQUE', bots: 'BOTS', country: 'COUNTRY', cities: 'CITIES', from: 'FROM',
    recent: 'RECENT (humans; bots hidden)', noHumans: '  no human visits in this range',
    fullDashboard: 'Full dashboard: ', unknown: 'unknown', unknownPlace: 'unknown location',
    alreadyWatching: 'Already watching. Type ', toEnd: ' to end.',
    liveNote: ' · new visits appear here as they happen (bots hidden). Type ',
    activeNow: 'active now: ', person: 'person', people: 'people',
    tokenRefused: 'token not accepted.',
    statsOff: 'stats are off on the server (HUB_STATS_TOKEN not set).',
    serverAnswered: function (c) { return 'server answered ' + c + '.'; },
    ago: function (v, u) { return v + u + ' ago'; }
  };

  var HELP = lang === 'fr' ? [
    ['whoami', 'qui écrit ceci, et sur quoi'],
    ['posts', 'lister les articles récents'],
    ['open <n>', 'ouvrir l’article numéro n de la liste'],
    ['topics', 'les cinq disciplines, avec le nombre d’articles'],
    ['lab', 'télémétrie en direct du serveur derrière cette page'],
    ['stack', 'outils et plateformes utilisés'],
    ['services', 'ce que je construis pour mes clients, avec les prix'],
    ['price <service>', 'paliers de prix pour serveurs domestiques ou sites web'],
    ['hire', 'comment m’embaucher'],
    ['search <q>', 'rechercher dans tous les articles'],
    ['contact', 'où me trouver'],
    ['visitors [days]', 'qui a visité et d’où (propriétaire : déverrouiller d’abord)'],
    ['visitors live', 'suivre les nouvelles visites en direct ; stop pour arrêter'],
    ['unlock <token>', 'déverrouiller les stats de visites avec le jeton'],
    ['lock', 'oublier le jeton de stats'],
    ['stop', 'arrêter un visitors live en cours'],
    ['clear', 'effacer l’écran']
  ] : [
    ['whoami', 'who writes this, and about what'],
    ['posts', 'list recent write-ups'],
    ['open <n>', 'open post number n from the list'],
    ['topics', 'the five disciplines, with post counts'],
    ['lab', 'live telemetry from the server behind this page'],
    ['stack', 'tools and platforms in use'],
    ['services', 'what I build for clients, with prices'],
    ['price <service>', 'price tiers for home servers or websites'],
    ['hire', 'how to hire me'],
    ['search <q>', 'search every post'],
    ['contact', 'where to find me'],
    ['visitors [days]', 'who visited and from where (owner: unlock first)'],
    ['visitors live', 'watch new visits as they happen; stop to end'],
    ['unlock <token>', 'unlock visitor stats with the stats token'],
    ['lock', 'forget the stats token'],
    ['stop', 'stop a running visitors live'],
    ['clear', 'clear the screen']
  ];

  var cmds = {
    help: function () {
      print([T.available].concat(HELP.map(function (h) {
        return [' • ', hl(pad(h[0], 16)), h[1]];
      })));
    },
    whoami: function () {
      print([
        T.whoLine,
        [pad(T.focus, 13), T.focusVal],
        [pad(T.work, 13), T.workVal],
        [pad(T.hosting, 13), T.hostingVal],
        [pad(T.more, 13), { t: url('/about'), href: url('/about') }]
      ]);
    },
    posts: function () {
      if (!posts.length) return print([T.nothingPublished]);
      print(posts.map(function (p, i) {
        return [dim('[' + (i + 1) + '] '), { t: p.t, href: local(p.u) }, dim('  ' + p.c + ' · ' + p.d)];
      }).concat([[dim(T.typeOpen), hl('open <n>'), dim(T.toRead), { t: T.allPosts(data.total || posts.length), href: url('/posts') }, dim('.')]]));
    },
    ls: function () { cmds.posts(); },
    open: function (arg) {
      var p = posts[parseInt(arg, 10) - 1];
      if (!p) return print([{ t: T.openErr(arg || T.missingNumber), cls: 'bad' }]);
      print([T.opening, { t: p.t, href: local(p.u) }, ' …']);
      location.href = local(p.u);
    },
    topics: function () {
      print(topics.map(function (t) {
        return [' • ', { t: pad(t.n, 14), href: local(t.u) }, dim(T.postWord(t.k))];
      }));
    },
    lab: function () {
      var out = print([dim(T.fetchingLab)]);
      fetch('/api/lab', { cache: 'no-store' })
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (d) {
          hist.removeChild(out);
          var n = d.now || {};
          var pct = function (v) { return v == null ? '—' : Math.round(v) + '%'; };
          var up = function (v) { return v === true ? { t: T.up, cls: 'good' } : (v === false ? { t: T.down, cls: 'bad' } : dim(T.na)); };
          var s = d.uptime && d.uptime.host_s, sweep = d.agents && d.agents.sweep;
          var days = s ? Math.floor(s / 86400) + T.dayUnit + ' ' + Math.floor((s % 86400) / 3600) + 'h' : '—';
          var agents = !(d.agents && d.agents.online) ? dim(T.offline)
            : !sweep ? dim(T.sweepPending)
            : sweep.attention ? { t: T.flagged(sweep.attention, sweep.results.length), cls: 'warnc' }
            : { t: T.nominal(sweep.results.length), cls: 'good' };
          print([
            [pad(T.cpu, 13), hl(pct(n.cpu)), '   ', pad(T.memory, 9), hl(pct(n.memory))],
            [pad(T.disk, 13), hl(pct(n.disk)), '   ', pad(T.edge, 9), hl(n.latency_ms == null ? '—' : n.latency_ms + ' ms')],
            [pad('HTTPS', 13), up(n.edge_ok), '   ', pad('TUNNEL', 9), up(n.tunnel), '   ', pad('SITE', 6), up(n.site)],
            [pad(T.uptime, 13), days],
            [pad(T.agents, 13), agents],
            [dim(T.fullView), { t: url('/lab'), href: url('/lab') }]
          ]);
        })
        .catch(function () {
          hist.removeChild(out);
          print([{ t: T.labErr, cls: 'bad' }]);
        });
    },
    stack: function () {
      print([
        [pad(T.cloud, 10), 'AWS · Azure · GCP · Terraform'],
        [pad(T.infra, 10), 'Proxmox · GNS3 · Docker · Kubernetes · Linux · systemd'],
        [pad(T.network, 10), 'Cloudflare Tunnel · Nginx · ZeroTier · Let\'s Encrypt'],
        [pad(T.security, 10), 'Kali · Nmap · Metasploit · Burp · GVM'],
        [pad(T.code, 10), 'Python · FastAPI · Go · TypeScript · React · PostgreSQL']
      ]);
    },
    services: function () {
      if (!services.length) return print([T.servicesAt, { t: url('/services'), href: url('/services') }, '.']);
      var lines = [[hl(T.servicesLabel), dim(T.pricesCad)]];
      services.forEach(function (s) {
        lines.push([{ t: s.name, href: url('/services') + '#' + s.id }, dim('  ' + s.range + '  ·  ' + s.tag)]);
      });
      lines.push([dim(T.typePrice), hl('price <service>'), dim(T.priceTiers), hl('hire'), dim(T.hireTouch)]);
      print(lines);
    },
    price: function (arg) {
      var a = (arg || '').toLowerCase();
      var match = null;
      if (a) {
        match = services.filter(function (s) {
          return s.id === a || s.name.toLowerCase().indexOf(a) >= 0
            || (a === 'server' || a === 'servers' || a === 'home' || a === 'mini'
                || a === 'serveur' || a === 'serveurs' || a === 'maison') && s.id === 'home-servers'
            || (a === 'web' || a === 'website' || a === 'websites' || a === 'site' || a === 'sites') && s.id === 'websites';
        })[0];
        if (!match) return print([{ t: T.priceErr(arg), cls: 'bad' }]);
      }
      var list = match ? [match] : services;
      var lines = [];
      list.forEach(function (s) {
        lines.push([hl(s.name.toUpperCase()), dim('  ' + s.range)]);
        (s.tiers || []).forEach(function (t) {
          lines.push([' • ', hl(pad(t.name, 18)), t.price, dim(' CAD')]);
        });
      });
      lines.push([dim(T.fullDetails), { t: url('/services'), href: url('/services') }]);
      print(lines);
    },
    hire: function () {
      print([
        [pad(T.email, 10), { t: 'spencerawlson.spad@gmail.com', href: 'mailto:spencerawlson.spad@gmail.com' }],
        [pad(T.servicesLabel, 10), { t: url('/services'), href: url('/services') }],
        [dim(T.hireNote)]
      ]);
    },
    search: function (arg) {
      if (!arg) return print([{ t: T.searchErr, cls: 'bad' }]);
      print([T.searching, hl(arg), ' …']);
      location.href = url('/search') + '?q=' + encodeURIComponent(arg);
    },
    contact: function () {
      print([
        [pad(T.email, 10), { t: 'spencerawlson.spad@gmail.com', href: 'mailto:spencerawlson.spad@gmail.com' }],
        [pad('GITHUB', 10), { t: 'github.com/spencerawlson', href: 'https://github.com/spencerawlson' }],
        [pad(T.about, 10), { t: url('/about'), href: url('/about') }]
      ]);
    },
    clear: function () { hist.textContent = ''; },

    /* Owner-only: the same token and endpoint as the /stats dashboard. */
    unlock: function (arg) {
      if (!arg) return print([{ t: T.unlockUsage, cls: 'bad' }]);
      var out = print([dim(T.checkingToken)]);
      api('/api/visitors?days=1&recent=0', arg).then(function () {
        hist.removeChild(out);
        setToken(arg);
        print([{ t: T.unlocked, cls: 'good' }, dim(T.unlockedNote), hl('visitors'), dim(T.orWord), hl('visitors 30'), dim('.')]);
      }, function (e) { hist.removeChild(out); print([{ t: 'unlock: ' + e.message, cls: 'bad' }]); });
    },
    lock: function () { stopWatch(true); setToken(null); print([T.lockedDone]); },
    stop: function () { if (!stopWatch()) print([dim(T.nothingRunning)]); },
    visitors: function (arg) {
      var t = token();
      if (!t) return print([[{ t: T.visitorsLocked, cls: 'warnc' }, T.visitorsLockedNote, hl('unlock <token>'), T.visitorsLockedTail, { t: url('/stats'), href: url('/stats') }, '.']]);
      if (/^(live|watch|-f)$/i.test(arg)) return startWatch(t);
      var days = Math.max(1, Math.min(365, parseInt(arg, 10) || 7));
      var out = print([dim(T.fetchingVisitors)]);
      api('/api/visitors?days=' + days + '&recent=100', t).then(function (d) {
        hist.removeChild(out);
        var list = function (rows, label) {
          return (rows || []).slice(0, 5).map(function (r) { return label(r) + ' ' + r.views; }).join(' · ') || '—';
        };
        var lines = [
          [hl(T.visitorsHead), dim(T.lastRange(days))],
          [pad(T.views, 9), hl(String(d.views)), '    ', pad(T.unique, 8), hl(String(d.visitors)), '    ', pad(T.bots, 6), dim(String(d.bot_views))],
          [pad(T.country, 9), list(d.countries, function (r) { return r.name || r.k; })],
          [pad(T.cities, 9), list((d.points || []).filter(function (p) { return p.level === 'city'; }),
                             function (p) { return p.label.split(',')[0]; })],
          [pad(T.from, 9), list(d.referrers, function (r) { return r.k; })],
          [dim(T.recent)]
        ];
        var humans = (d.recent || []).filter(function (r) { return !r.bot; });
        humans.slice(0, 12).forEach(function (r) {
          var where = [r.city, r.country].filter(Boolean).join(', ') || T.unknown;
          lines.push([dim(pad(ago(r.at), 9)), pad(where, 20).slice(0, 20), ' ', pad(r.path, 22).slice(0, 22),
                      dim(' ' + r.device + '/' + r.browser + ' · ' + (r.ip || ''))]);
        });
        if (!humans.length) lines.push([dim(T.noHumans)]);
        lines.push([dim(T.fullDashboard), { t: url('/stats'), href: url('/stats') }]);
        print(lines);
      }, function (e) { hist.removeChild(out); print([{ t: 'visitors: ' + e.message, cls: 'bad' }]); });
    }
  };
  cmds.who = cmds.visitors;
  cmds.servers = cmds.services;

  /* visitors live: poll the live feed every 5 s and print each new human visit. */
  var watch = null;
  function visitLine(r) {
    var where = [r.city, r.country].filter(Boolean).join(', ') || T.unknown;
    return [{ t: '● ', cls: 'good' }, dim(pad(new Date(r.at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }), 10)),
            pad(where, 20).slice(0, 20), ' ', pad(r.path, 22).slice(0, 22), dim(' ' + r.device + '/' + r.browser + ' · ' + (r.ip || ''))];
  }
  function startWatch(t) {
    if (watch) return print([dim(T.alreadyWatching), hl('stop'), dim(T.toEnd)]);
    watch = { cursor: null, active: null, timer: null };
    print([[{ t: 'LIVE', cls: 'good' }, dim(T.liveNote), hl('stop'), dim(T.toEnd)]]);
    var poll = function () {
      if (!watch || document.hidden) return;
      api('/api/visitors/live' + (watch.cursor == null ? '' : '?since=' + watch.cursor), token() || t).then(function (d) {
        if (!watch) return;
        if (d.active_now !== watch.active) {
          watch.active = d.active_now;
          var places = {};
          (d.active || []).forEach(function (a) {
            var p = a.point ? a.point.label : T.unknownPlace;
            places[p] = (places[p] || 0) + 1;
          });
          var where = Object.keys(places).map(function (p) { return p + (places[p] > 1 ? ' ×' + places[p] : ''); }).join(' · ');
          print([[dim(T.activeNow), hl(String(d.active_now)), dim(' ' + (d.active_now === 1 ? T.person : T.people)),
                  where ? dim(' — ' + where) : null].filter(Boolean)]);
        }
        d.visits.filter(function (v) { return !v.bot; }).forEach(function (v) { print([visitLine(v)]); });
        watch.cursor = d.last_id;
      }, function (e) { print([{ t: 'live: ' + e.message, cls: 'bad' }]); stopWatch(true); });
    };
    watch.timer = setInterval(poll, 5000);
    poll();
  }
  function stopWatch(quiet) {
    if (!watch) return false;
    clearInterval(watch.timer); watch = null;
    if (!quiet) print([dim(T.stopped)]);
    return true;
  }

  var KEY = 'spencerlab.statsToken';
  function token() { try { return sessionStorage.getItem(KEY); } catch (e) { return null; } }
  function setToken(t) { try { t ? sessionStorage.setItem(KEY, t) : sessionStorage.removeItem(KEY); } catch (e) {} }
  function api(url, t) {
    return fetch(url, { headers: { Authorization: 'Bearer ' + t }, cache: 'no-store' }).then(function (r) {
      if (r.status === 401) { if (t === token()) setToken(null); throw new Error(T.tokenRefused); }
      if (r.status === 503) throw new Error(T.statsOff);
      if (!r.ok) throw new Error(T.serverAnswered(r.status));
      return r.json();
    });
  }
  function ago(iso) {
    var s = Math.max(0, Math.round((Date.now() - Date.parse(iso)) / 1000));
    return s < 60 ? T.ago(s, 's') : s < 3600 ? T.ago(Math.round(s / 60), 'm')
      : s < 86400 ? T.ago(Math.round(s / 3600), 'h') : T.ago(Math.round(s / 86400), T.dayUnit);
  }

  function run(raw) {
    var line = (raw || '').trim();
    if (!line) return;
    var sp = line.indexOf(' ');
    var name = (sp < 0 ? line : line.slice(0, sp)).toLowerCase();
    var arg = sp < 0 ? '' : line.slice(sp + 1).trim();
    var shown = name === 'unlock' && arg ? 'unlock ' + new Array(Math.min(arg.length, 12) + 1).join('•') : line;
    if (name !== 'unlock') { past.push(line); at = past.length; }
    if (name === 'clear') return cmds.clear();
    echo(shown);
    if (cmds.hasOwnProperty(name)) cmds[name](arg);
    else print([{ t: T.cmdNotFound(name), cls: 'bad' }, [T.typeHelp[0], hl('help'), T.typeHelp[1]]]);
  }

  /* Size the input to its text (monospace ch) so the idle block cursor
     sits right after the placeholder/typed command, not at the far edge. */
  function sizeInput() {
    var n = Math.max(input.value.length || (input.placeholder || '').length, 1);
    input.style.width = n + 'ch';
  }
  sizeInput();
  input.addEventListener('input', function () {
    input.type = /^\s*unlock\s/i.test(input.value) ? 'password' : 'text';   // hide the token as it's typed
    sizeInput();
  });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { run(input.value); input.value = ''; input.type = 'text'; sizeInput(); }
    else if (e.key === 'ArrowUp' && at > 0) { e.preventDefault(); input.value = past[--at]; sizeInput(); }
    else if (e.key === 'ArrowDown') { e.preventDefault(); at = Math.min(at + 1, past.length); input.value = past[at] || ''; sizeInput(); }
  });
  body.addEventListener('click', function (e) {
    if (e.target.tagName !== 'A' && !window.getSelection().toString()) input.focus({ preventScroll: true });
  });
  root.querySelectorAll('[data-cmd]').forEach(function (b) {
    b.addEventListener('click', function () { run(b.getAttribute('data-cmd')); });
  });
})();
