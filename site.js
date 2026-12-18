const $ = id => document.getElementById(id);
const WORK = [
  {id:'blizzard-research',name:'Blizzard Research',type:'Technology',note:'An age and research-use check set against an arctic landscape.'},
  {id:'phone-depot',name:'Phone Depot',type:'Retail',note:'A bilingual storefront for comparing phones, plans and repairs.'},
  {id:'okovanggoai',name:'Okovanggo AI',type:'Technology',note:'A studio homepage that introduces three AI platforms.'},
  {id:'ciao-capri', name:'Ciao Capri', type:'Italian restaurant', note:'A warm Italian look built around their own storefront photo.'},
  {id:'cultured-crowns', name:'Cultured Crowns Studio', type:'Beauty studio', note:'Explore hair, nail and lash services, check prices and book with a Richmond stylist.'},
  {id:'edwards-catering', name:'Edwards Catering', type:'Family catering', note:'An elegant layout using their own event photos.'},
  {id:'hot-house-yoga', name:'Hot House Yoga', type:'Hot yoga studio', note:'Bold type with one clear button: start your intro.'},
  {id:'mynd', name:'MYND Conservatory', type:'Yoga and movement studio', note:'A calm, earthy design with an easy Book a class button.'},
  {id:'onyx-skin', name:'Onyx Skin Oasis', type:'Skincare studio', note:'A soft, spa-like feel with Call and Book always close.'},
];

const groups = ['Technology','Retail','Technology','Food','Beauty','Food','Wellness','Wellness','Wellness'];
const filters = document.querySelector('.filters');
const grid = $('grid');
let list = WORK;
function filter(group) {
  list = WORK.filter((w,i) => group === 'All' || groups[i] === group);
  for (const el of filters.children) el.setAttribute('aria-pressed', el.textContent === group);
  grid.innerHTML = list.map(w => `
    <button class="card" data-id="${w.id}" aria-label="View ${w.name} preview">
      <span class="frame"><img src="work/${w.id}-hero.webp" width="1440" height="900" loading="lazy" alt=""></span>
      <span class="meta">${w.type}</span>
      <strong>${w.name} <span>↗</span></strong>
      <span class="desc">${w.note}</span>
    </button>`).join('');
}
for (const name of ['All', ...new Set(groups)]) {
  const button = document.createElement('button');
  button.textContent = name;
  button.onclick = () => filter(name);
  filters.append(button);
}
filter('All');
let featured = 0;
function feature(delta) {
  featured = (featured + delta + 3) % 3;
  const w = WORK[featured];
  $('hero-img').src = 'work/' + w.id + '-hero.webp';
  $('hero-img').alt = w.name + ' preview';
  $('featured').textContent = w.name;
  $('counter').textContent = '0' + (featured + 1) + ' / 03';
}
$('back').onclick = () => feature(-1);
$('next').onclick = () => feature(1);
const menu = document.querySelector('.menu');
function toggle(open) {
  menu.setAttribute('aria-expanded',open);
  menu.textContent = open ? '×' : '☰';
  $('nav').classList.toggle('open',open);
}
menu.onclick = () => toggle(!$('nav').classList.contains('open'));
document.querySelector('header').addEventListener('click',e=>{if(e.target.closest('a'))toggle(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && $('nav').classList.contains('open')){toggle(false);menu.focus()}});
let projects = WORK;
// ---- full-page viewer ----
const dlg = document.getElementById('viewer'), vImg = document.getElementById('v-img'), vBody = document.getElementById('v-body');
let cur = 0, mode = 'desk';
function show(i){
  cur = (i + projects.length) % projects.length; const w = projects[cur];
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

function openProject(items,i) {
  projects = items;
  cur = i;
  setMode(matchMedia('(max-width:760px)').matches ? 'mob' : 'desk');
  dlg.showModal();
}
grid.onclick = e => {
  const target = e.target.closest('[data-id]');
  if (target) openProject(list,list.findIndex(w=>w.id===target.dataset.id));
};
$('expand').onclick = () => openProject(WORK,featured);
document.getElementById('v-desk').onclick = () => setMode('desk');
document.getElementById('v-mob').onclick = () => setMode('mob');
document.getElementById('v-prev').onclick = () => show(cur - 1);
document.getElementById('v-next').onclick = () => show(cur + 1);
document.getElementById('v-close').onclick = () => dlg.close();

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
    btn.disabled = false; btn.textContent = 'Request my preview ↗';
    $('form-note').textContent = 'We could not send the form. Send the draft in your email app or contact anotida.h@anowebstudio.com.';
  }
});
