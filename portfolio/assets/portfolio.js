/* Portfolio page script: theme, sticky header, reveal-on-scroll, table of contents, architecture diagrams.
   An external file so the site's Content-Security-Policy can keep blocking inline scripts. */
(function () {
  var root = document.documentElement;
  root.classList.remove('no-js');

  // ---- theme: system by default, remembered when the visitor picks one ----
  var saved = null;
  try { saved = localStorage.getItem('ah-theme'); } catch (e) {}
  if (saved === 'light' || saved === 'dark') root.setAttribute('data-theme', saved);
  function current() {
    var t = root.getAttribute('data-theme');
    if (t) return t;
    return window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
    function label() { b.setAttribute('aria-label', current() === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'); }
    label();
    b.addEventListener('click', function () {
      var next = current() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('ah-theme', next); } catch (e) {}
      label();
    });
  });

  // ---- header border once scrolled ----
  var top = document.querySelector('.top');
  if (top) {
    var onScroll = function () { top.classList.toggle('scrolled', window.scrollY > 8); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  }

  // ---- reveal on scroll ----
  var els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('in'); }); }

  // ---- case-study table of contents: highlight the section in view ----
  var links = document.querySelectorAll('.toc a');
  if (links.length && 'IntersectionObserver' in window) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var tio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) {
          links.forEach(function (a) { a.classList.remove('on'); });
          var a = map[e.target.id]; if (a) a.classList.add('on');
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) tio.observe(s); });
  }

  // ---- architecture diagrams: each node is a button; its notes show below ----
  document.querySelectorAll('.arch').forEach(function (arch) {
    var nodes = arch.querySelectorAll('.node');
    var out = arch.querySelector('.detail');
    function pick(n) {
      nodes.forEach(function (x) { x.setAttribute('aria-pressed', x === n ? 'true' : 'false'); });
      var tags = (n.getAttribute('data-tech') || '').split('|').filter(Boolean);
      out.innerHTML = '';
      var h = document.createElement('h4'); h.textContent = n.querySelector('.t').textContent;
      var p = document.createElement('p'); p.textContent = n.getAttribute('data-detail') || '';
      out.appendChild(h); out.appendChild(p);
      if (tags.length) {
        var ul = document.createElement('ul'); ul.className = 'tags';
        tags.forEach(function (t) { var li = document.createElement('li'); li.textContent = t; ul.appendChild(li); });
        out.appendChild(ul);
      }
    }
    nodes.forEach(function (n) { n.addEventListener('click', function () { pick(n); }); });
    if (nodes.length) pick(nodes[0]);
  });

  var yr = document.getElementById('yr');
  if (yr) yr.textContent = new Date().getFullYear();
})();
