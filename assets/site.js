/* Shared behaviour for the encyclopedia's research pages: theme, table of contents, Mermaid diagrams. */
(function () {
  var root = document.documentElement;
  try { if (localStorage.getItem('theme') === 'dark') root.classList.add('dark'); } catch (e) {}
  document.addEventListener('DOMContentLoaded', function () {
    var th = document.getElementById('theme');
    if (th) th.onclick = function () {
      root.classList.toggle('dark');
      try { localStorage.setItem('theme', root.classList.contains('dark') ? 'dark' : 'light'); } catch (e) {}
    };
    var tb = document.getElementById('tocbox');
    if (tb) {
      if (innerWidth > 900) tb.open = true;
      tb.addEventListener('click', function (e) { if (e.target.closest('a') && innerWidth <= 900) tb.open = false; });
    }
    if (window.mermaid && document.querySelector('pre.mermaid')) {
      mermaid.initialize({startOnLoad: false, deterministicIds: true, deterministicIDSeed: 'hadeeth', theme: 'base',
        securityLevel: 'strict', flowchart: {htmlLabels: true, curve: 'basis'},
        themeVariables: {fontFamily: 'Tahoma, Arial, sans-serif', fontSize: '15px', primaryColor: '#e3efe7',
          primaryBorderColor: '#18765a', primaryTextColor: '#18372e', lineColor: '#567267',
          clusterBkg: '#f4f6f1', clusterBorder: '#d9ae66', tertiaryColor: '#fff8ea'}});
      mermaid.run({querySelector: 'pre.mermaid'}).then(function () {
        if (innerWidth >= 700) return;
        document.querySelectorAll('pre.mermaid svg').forEach(function (s) {
          var w = (s.viewBox && s.viewBox.baseVal && s.viewBox.baseVal.width) || 0;
          if (w > innerWidth) { s.style.maxWidth = 'none'; s.style.width = Math.round(w * 0.8) + 'px'; }
        });
      });
    }
  });
})();
