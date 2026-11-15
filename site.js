/* anowebstudio.com page script (moved out of index.html so the Content-Security-Policy can block inline scripts) */
// ---- the previews (HD screenshots in /work) ----
const WORK = [
  {id:'ciao-capri', name:'Ciao Capri', type:'Italian restaurant', note:'A warm Italian look built around their own storefront photo.'},
  {id:'laser-car-wash', name:'Ye Olde Laser Car Wash', type:'24-hour car wash', note:'Prices and the unlimited plan right at the top.'},
  {id:'edwards-catering', name:'Edwards Catering', type:'Family catering', note:'An elegant layout using their own event photos.'},
  {id:'hot-house-yoga', name:'Hot House Yoga', type:'Hot yoga studio', note:'Bold type with one clear button: start your intro.'},
  {id:'mynd', name:'MYND Conservatory', type:'Yoga and movement studio', note:'A calm, earthy design with an easy Book a class button.'},
  {id:'onyx-skin', name:'Onyx Skin Oasis', type:'Skincare studio', note:'A soft, spa-like feel with Call and Book always close.'},
];
const grid = document.getElementById('grid');
grid.innerHTML = WORK.map((w, i) => `
  <article class="card reveal">
    <button class="shot" data-i="${i}" aria-label="See the full ${w.name} preview">
      <div class="browser"><div class="bar"><i></i><i></i><i></i></div>
        <picture>
          <source media="(max-width: 760px)" srcset="work/${w.id}-phone.webp" width="600" height="1298">
          <img src="work/${w.id}-hero.webp" alt="${w.name} homepage preview" width="1920" height="1200" decoding="async">
        </picture></div>
      <span class="open">See full page ↗</span>
    </button>
    <div class="info">
      <div><h3>${w.name}</h3><div class="type">${w.type}</div><p>${w.note}</p></div>
      <button class="view" data-i="${i}">View full page →</button>
    </div>
  </article>`).join('');

// ---- full-page viewer ----
const dlg = document.getElementById('viewer'), vImg = document.getElementById('v-img'), vBody = document.getElementById('v-body');
let cur = 0, mode = 'desk', lenis = null;
function show(i){
  cur = (i + WORK.length) % WORK.length; const w = WORK[cur];
  document.getElementById('v-title').textContent = w.name;
  document.getElementById('v-type').textContent = w.type;
  vImg.src = `work/${w.id}-${mode === 'desk' ? 'page' : 'phonepage'}.webp`;
  vImg.alt = `${w.name} preview, ${mode === 'desk' ? 'computer' : 'phone'} view`;
  vBody.scrollTop = 0;
}
function setMode(m){
  mode = m; vBody.className = 'v-body ' + m;
  document.getElementById('v-desk').setAttribute('aria-pressed', m === 'desk');
  document.getElementById('v-mob').setAttribute('aria-pressed', m === 'mob');
  show(cur);
}
// phone or laptop? (small screen, or a touch screen that isn't tablet-wide)
const isPhone = () => matchMedia('(max-width: 760px), (pointer: coarse) and (max-width: 1024px) and (orientation: portrait)').matches;
grid.addEventListener('click', e => { const b = e.target.closest('[data-i]'); if (!b) return;
  setMode(isPhone() ? 'mob' : 'desk'); show(+b.dataset.i); dlg.showModal(); lenis && lenis.stop(); });

// swipe rows on phones: little dots that follow the swipe
document.querySelectorAll('[data-swipe]').forEach(row => {
  const dots = document.createElement('div'); dots.className = 'dots'; dots.setAttribute('aria-hidden', 'true');
  const items = [...row.children];
  dots.innerHTML = items.map(() => '<i></i>').join('');
  row.after(dots);
  const mark = () => {
    const mid = row.scrollLeft + row.clientWidth / 2;
    let best = 0, d = 1e9;
    items.forEach((it, i) => { const c = it.offsetLeft + it.offsetWidth / 2, dd = Math.abs(c - mid); if (dd < d) { d = dd; best = i; } });
    [...dots.children].forEach((dot, i) => dot.classList.toggle('on', i === best));
  };
  row.addEventListener('scroll', () => requestAnimationFrame(mark), {passive: true});
  // pricing starts on the most popular plan
  const start = row.querySelector('[data-start]');
  const go = () => { if (start && row.scrollWidth > row.clientWidth) row.scrollLeft = start.offsetLeft - (row.clientWidth - start.offsetWidth) / 2; mark(); };
  addEventListener('load', go); go();
});
document.getElementById('v-desk').onclick = () => setMode('desk');
document.getElementById('v-mob').onclick = () => setMode('mob');
document.getElementById('v-prev').onclick = () => show(cur - 1);
document.getElementById('v-next').onclick = () => show(cur + 1);
document.getElementById('v-close').onclick = () => dlg.close();
dlg.addEventListener('close', () => lenis && lenis.start());
dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
dlg.addEventListener('keydown', e => { if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); });

// ---- small things ----
document.getElementById('yr').textContent = new Date().getFullYear();
document.querySelectorAll('[data-plan]').forEach(a => a.addEventListener('click', () => { document.getElementById('plan').value = a.dataset.plan; }));
// Contact form: sent to Netlify Forms (which emails it to you). If that isn't available, fall back to the email app.
document.getElementById('form').addEventListener('submit', async e => {
  e.preventDefault();
  const form = e.target, f = new FormData(form), btn = document.getElementById('send');
  btn.disabled = true; btn.textContent = 'Sending…';
  try {
    const r = await fetch('/', {method: 'POST', headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                                body: new URLSearchParams(f).toString()});
    if (!r.ok) throw new Error(r.status);
    form.hidden = true;
    const t = document.getElementById('thanks'); t.hidden = false; t.focus();
  } catch (err) {
    const body = `Name: ${f.get('name')}\nBusiness: ${f.get('business')}\nEmail: ${f.get('email')}\nCurrent website: ${f.get('site') || '-'}\nPhone: ${f.get('phone') || '-'}\nPlan: ${f.get('plan')}\n\n${f.get('msg') || ''}`;
    location.href = 'mailto:anotida.h@anowebstudio.com?subject=' + encodeURIComponent('Free preview: ' + f.get('business')) + '&body=' + encodeURIComponent(body);
    btn.disabled = false; btn.textContent = 'Send and get my free preview';
  }
});

// ---- motion (skipped if the visitor prefers less motion) ----
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
if (window.gsap && window.ScrollTrigger && !reduce) {
  gsap.registerPlugin(ScrollTrigger);
  if (window.Lenis) {
    lenis = new Lenis({lerp: 0.12});
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
      const t = document.querySelector(a.getAttribute('href'));
      if (t) { e.preventDefault(); lenis.scrollTo(t, {offset: a.getAttribute('href') === '#top' ? 0 : -76}); }
    }));
  }
  // fade sections in as they come on screen (the browser's own visibility check, so it works with any scrolling)
  const show = el => { if (el.dataset.shown) return; el.dataset.shown = 1; gsap.to(el, {opacity: 1, y: 0, duration: .8, ease: 'power3.out'}); };
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }), {rootMargin: '0px 0px -8% 0px'});
  document.querySelectorAll('.reveal').forEach(el => io.observe(el));
  // safety net: nothing stays hidden, whatever happens
  setTimeout(() => document.querySelectorAll('.reveal').forEach(el => { el.style.opacity = 1; el.style.transform = 'none'; }), 4000);
  gsap.from('.s-c', {y: 80, opacity: 0, duration: 1.2, delay: .2, ease: 'power3.out'});
  gsap.from('.s-l', {x: 60, opacity: 0, duration: 1.2, delay: .45, ease: 'power3.out'});
  gsap.from('.s-r', {x: -60, opacity: 0, duration: 1.2, delay: .45, ease: 'power3.out'});
  gsap.from('.stage .ph', {y: 60, opacity: 0, duration: 1.1, delay: .7, ease: 'power3.out'});
  gsap.to('.s-l', {rotateY: 8, ease: 'none', scrollTrigger: {trigger: '.stage', start: 'top 80%', end: 'bottom top', scrub: true}});
  gsap.to('.s-r', {rotateY: -8, ease: 'none', scrollTrigger: {trigger: '.stage', start: 'top 80%', end: 'bottom top', scrub: true}});
} else {
  document.documentElement.classList.remove('js');
}
