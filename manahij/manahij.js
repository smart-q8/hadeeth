/* Six-books section: lab tabs, comparison picker, quiz. Every page reads fully without it. */
(function () {
  document.documentElement.classList.add('js');
  document.addEventListener('DOMContentLoaded', function () {
    var tabs = [].slice.call(document.querySelectorAll('.tabs [role=tab]'));
    if (tabs.length) {
      var show = function (id, focus) {
        if (!tabs.some(function (t) { return t.hash === '#' + id; })) id = tabs[0].hash.slice(1);
        tabs.forEach(function (t) {
          var on = t.hash === '#' + id;
          t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
          document.getElementById(t.hash.slice(1)).hidden = !on;
          if (on) { var p = t.parentNode; p.scrollLeft += t.getBoundingClientRect().left - p.getBoundingClientRect().left - p.clientWidth / 2 + t.offsetWidth / 2; if (focus) t.focus({preventScroll: true}); }
        });
      };
      tabs.forEach(function (t, i) {
        t.addEventListener('click', function (e) { e.preventDefault(); history.replaceState(null, '', t.hash); show(t.hash.slice(1)); });
        t.addEventListener('keydown', function (e) {
          var d = e.key === 'ArrowLeft' ? 1 : e.key === 'ArrowRight' ? -1 : 0; // right-to-left order
          if (d) { e.preventDefault(); var n = tabs[(i + d + tabs.length) % tabs.length]; history.replaceState(null, '', n.hash); show(n.hash.slice(1), true); }
          else if (e.key === ' ') { e.preventDefault(); t.click(); }
        });
      });
      show(location.hash.slice(1));
      if (location.hash) scrollTo(0, 0);
      addEventListener('hashchange', function () { show(location.hash.slice(1)); });
    }

    var matrix = document.getElementById('matrix'), pick = document.querySelector('.pick');
    if (matrix && pick) {
      pick.hidden = false;
      var chips = [].slice.call(pick.querySelectorAll('.chip'));
      var draw = function () {
        var on = chips.filter(function (c) { return c.getAttribute('aria-pressed') === 'true'; }).map(function (c) { return +c.dataset.col; });
        matrix.querySelectorAll('tr').forEach(function (r) {
          [].forEach.call(r.children, function (c, i) { c.hidden = i > 0 && on.length > 0 && on.indexOf(i) < 0; });
        });
      };
      chips.forEach(function (c, i) {
        if (innerWidth < 700 && i < 2) c.setAttribute('aria-pressed', 'true');
        c.addEventListener('click', function () { c.setAttribute('aria-pressed', c.getAttribute('aria-pressed') !== 'true'); draw(); });
      });
      draw();
    }

    var qs = document.querySelectorAll('.quiz'), done = 0, right = 0, score = document.querySelector('.score');
    qs.forEach(function (q) {
      q.addEventListener('click', function (e) {
        var b = e.target.closest('.chip');
        if (!b || q.classList.contains('done')) return;
        q.classList.add('done'); done++;
        var ok = b.dataset.b === q.dataset.a;
        if (ok) right++; else b.classList.add('wrong');
        q.querySelectorAll('.chip').forEach(function (c) { if (c.dataset.b === q.dataset.a) c.classList.add('right'); c.disabled = true; });
        q.querySelector('.ans').insertAdjacentText('afterbegin', ok ? 'أصبت. ' : 'الجواب: ');
        score.hidden = false; score.textContent = 'أصبت في ' + right + ' من ' + done + (done === qs.length ? '. اكتملت الأسئلة.' : '');
      });
    });
  });
})();
