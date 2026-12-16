/* Combined menu dropdowns: one open at a time, close on outside click / Esc. */
(function () {
  var groups = document.querySelectorAll('.nav-group');
  if (!groups.length) return;
  groups.forEach(function (g) {
    g.addEventListener('toggle', function () {
      if (g.open) groups.forEach(function (o) { if (o !== g) o.open = false; });
    });
  });
  document.addEventListener('click', function (e) {
    groups.forEach(function (g) { if (g.open && !g.contains(e.target)) g.open = false; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') groups.forEach(function (g) { g.open = false; });
  });
})();
