// Animated home hero: living network canvas, scroll parallax, rack tilt,
// scroll reveals. No dependencies; respects prefers-reduced-motion.
(function () {
  var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hero = document.querySelector('.anim-hero');
  if (!hero) return;

  // --- network canvas ---
  var cv = document.getElementById('hero-net');
  if (cv) {
    var ctx = cv.getContext('2d'), W = 0, H = 0, nodes = [], mouse = { x: -9999, y: -9999 };
    function size() {
      var r = hero.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
      W = r.width; H = r.height;
      cv.width = W * d; cv.height = H * d;
      ctx.setTransform(d, 0, 0, d, 0, 0);
      var n = Math.min(90, Math.floor(W * H / 16000));
      nodes = Array.from({ length: n }, function () {
        return {
          x: Math.random() * W, y: Math.random() * H,
          vx: (Math.random() - .5) * .45, vy: (Math.random() - .5) * .45,
          r: Math.random() * 2 + 1.2, amber: Math.random() < .14
        };
      });
    }
    size();
    addEventListener('resize', size);
    hero.addEventListener('pointermove', function (e) {
      var r = cv.getBoundingClientRect();
      mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
    });
    hero.addEventListener('pointerleave', function () { mouse.x = mouse.y = -9999; });
    var running = true;
    new IntersectionObserver(function (es) {
      running = es[0].isIntersecting;
      if (running && !reduced) requestAnimationFrame(frame);
    }).observe(hero);
    function frame() {
      ctx.clearRect(0, 0, W, H);
      nodes.forEach(function (p) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > W) p.vx *= -1;
        if (p.y < 0 || p.y > H) p.vy *= -1;
        var dx = p.x - mouse.x, dy = p.y - mouse.y, d2 = dx * dx + dy * dy;
        if (d2 < 16000) { var d = Math.sqrt(d2) || 1; p.x += dx / d * 1.4; p.y += dy / d * 1.4; }
      });
      for (var i = 0; i < nodes.length; i++) for (var j = i + 1; j < nodes.length; j++) {
        var a = nodes[i], b = nodes[j], dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy;
        if (d2 < 15000) {
          ctx.strokeStyle = 'rgba(29,78,216,' + (.34 * (1 - d2 / 15000)) + ')';
          ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
        }
      }
      nodes.forEach(function (p) {
        ctx.fillStyle = p.amber ? 'rgba(245,158,11,.95)' : 'rgba(18,35,61,.75)';
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 7); ctx.fill();
      });
      if (!reduced && running) requestAnimationFrame(frame);
    }
    frame();
  }

  if (reduced) return;

  // --- hero parallax on scroll (lead column only; console stays put) ---
  var lead = document.getElementById('hero-lead');
  if (lead) {
    addEventListener('scroll', function () {
      var y = scrollY;
      if (y < innerHeight) {
        lead.style.transform = 'translateY(' + y * .18 + 'px)';
        lead.style.opacity = Math.max(0, 1 - y / (innerHeight * .95));
      }
    }, { passive: true });
  }

  // --- pegboard tilt toward pointer ---
  var peg = hero.querySelector('.pegboard');
  if (peg) {
    hero.addEventListener('pointermove', function (e) {
      if (innerWidth < 900) return;
      var x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
      peg.style.transform = 'perspective(1100px) rotateY(' + x * -6 + 'deg) rotateX(' + y * 4 + 'deg)';
    });
    hero.addEventListener('pointerleave', function () { peg.style.transform = ''; });
  }

  // --- scroll reveals (added by JS so no-JS stays fully visible) ---
  var targets = document.querySelectorAll(
    '.bench-section,.bench-row,.bench-step,.bench-faq,.explore-links a');
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { threshold: .12 });
  targets.forEach(function (el) { el.classList.add('reveal'); io.observe(el); });
})();

// --- work carousel prev/next (native swipe/scroll; no autoplay) ---
(function () {
  var track = document.querySelector('[data-work-track]');
  if (!track) return;
  var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function step(dir) {
    var card = track.querySelector('.work-card');
    var w = card ? card.getBoundingClientRect().width + 18 : 320;
    track.scrollBy({ left: dir * w, behavior: reduced ? 'auto' : 'smooth' });
  }
  var prev = document.querySelector('[data-work-prev]');
  var next = document.querySelector('[data-work-next]');
  if (prev) prev.addEventListener('click', function () { step(-1); });
  if (next) next.addEventListener('click', function () { step(1); });
})();
