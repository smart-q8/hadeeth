/* Shared behaviour for the encyclopedia: theme, table of contents, Mermaid diagrams, flow figure. */
(function () {
  var root = document.documentElement, saved = null;
  try { saved = localStorage.getItem('theme'); } catch (e) {}
  if (saved === 'dark') root.classList.add('dark');

  function diagrams() {
    var list = document.querySelectorAll('pre.mermaid');
    if (!window.mermaid || !list.length) return;
    var css = getComputedStyle(root), v = function (n) { return css.getPropertyValue(n).trim(); };
    list.forEach(function (p) {
      if (p.dataset.src === undefined) p.dataset.src = p.textContent;
      p.removeAttribute('data-processed'); p.textContent = p.dataset.src;
    });
    mermaid.initialize({startOnLoad: false, deterministicIds: true, deterministicIDSeed: 'hadeeth', theme: 'base',
      securityLevel: 'strict', flowchart: {htmlLabels: true, curve: 'basis'},
      themeVariables: {fontFamily: '"Readex Pro", Tahoma, sans-serif', fontSize: '15px', primaryColor: v('--soft'),
        primaryBorderColor: v('--accent'), primaryTextColor: v('--ink'), lineColor: v('--muted'), textColor: v('--ink'),
        edgeLabelBackground: v('--card'), clusterBkg: v('--bg'), clusterBorder: v('--line'), tertiaryColor: v('--bg')}});
    mermaid.run({nodes: list}).then(function () {
      if (innerWidth >= 700) return;
      document.querySelectorAll('pre.mermaid svg').forEach(function (s) {
        var w = (s.viewBox && s.viewBox.baseVal && s.viewBox.baseVal.width) || 0;
        if (w > innerWidth) { s.style.maxWidth = 'none'; s.style.width = Math.round(w * 0.8) + 'px'; }
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    var th = document.getElementById('theme');
    function label() { if (th) { var d = root.classList.contains('dark'); th.textContent = d ? 'نهاري' : 'ليلي'; th.setAttribute('aria-label', d ? 'التبديل إلى المظهر النهاري' : 'التبديل إلى المظهر الليلي'); } }
    label();
    if (th) th.onclick = function () {
      root.classList.toggle('dark'); label();
      try { localStorage.setItem('theme', root.classList.contains('dark') ? 'dark' : 'light'); } catch (e) {}
      diagrams();
    };
    var tb = document.getElementById('tocbox');
    if (tb) {
      if (innerWidth > 900) tb.open = true;
      tb.addEventListener('click', function (e) { if (e.target.closest('a') && innerWidth <= 900) tb.open = false; });
    }
    var cur = document.querySelector('.axisnav [aria-current]');
    if (cur) { var nav = cur.parentNode; nav.scrollLeft += cur.getBoundingClientRect().left - nav.getBoundingClientRect().left - nav.clientWidth / 2 + cur.offsetWidth / 2; }
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(diagrams);
    var up = document.querySelector('.top');
    if (up) { var vis = function () { up.classList.toggle('off', scrollY < 700); }; vis(); addEventListener('scroll', vis, {passive: true}); }
    // flow figure: point at a student or a book to isolate its threads
    document.querySelectorAll('.flow svg').forEach(function (svg) {
      function focus(key) {
        svg.classList.toggle('focus', !!key);
        svg.querySelectorAll('.rib,.in').forEach(function (p) { p.classList.toggle('on', !!key && (' ' + p.dataset.k + ' ').indexOf(' ' + key + ' ') >= 0); });
      }
      svg.querySelectorAll('[data-f]').forEach(function (n) {
        n.addEventListener('pointerenter', function () { focus(n.dataset.f); });
        n.addEventListener('pointerleave', function () { focus(''); });
        n.addEventListener('focusin', function () { focus(n.dataset.f); });
        n.addEventListener('focusout', function () { focus(''); });
      });
    });
  });
})();
