const $ = id => document.getElementById(id);
const WORK = [
  {id:'cultured-crowns', name:'Cultured Crowns Studio', type:'Beauty studio', group:'Beauty', note:'A lookbook leads visitors from hair, nails and lashes to pricing and online booking.'},
  {id:'phone-depot',name:'Phone Depot',type:'Retail',group:'Retail', note:'A bilingual storefront puts phones, repair options and prepaid plans in one place.'},
  {id:'blizzard-research',name:'Blizzard Research',type:'Technology',group:'Technology', note:'An age check and research agreement introduce the catalog against an arctic backdrop.'},
  {id:'okovanggoai',name:'Okovanggo AI',type:'Technology',group:'Technology', note:'Three product pages give each AI platform its own introduction.'},
  {id:'ciao-capri', name:'Ciao Capri', type:'Italian restaurant', group:'Food', note:'A storefront photo sets the scene with a direct link to call the restaurant.'},
  {id:'edwards-catering', name:'Edwards Catering', type:'Family catering', group:'Food', note:'Event photography and a clear contact option help families plan a catered gathering.'},
  {id:'hot-house-yoga', name:'Hot House Yoga', type:'Hot yoga studio', group:'Wellness', note:'An introductory offer gives first-time visitors a clear place to start.'},
  {id:'mynd', name:'MYND Conservatory', type:'Yoga and movement studio', group:'Wellness', note:'A class booking link sits above the fold on a calm, earth-toned homepage.'},
  {id:'onyx-skin', name:'Onyx Skin Oasis', type:'Skincare studio', group:'Beauty', note:'Clients can call or book a skincare appointment directly from the homepage.'},
];

const groups = WORK.map(w => w.group);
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
  $('v-type').textContent = w.type;
  $('brief-text').textContent = w.note;
  for (const id of ['v-next','v-prev']) $(id).hidden = projects.length < 2;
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
$('inquire').onclick = () => {
  const msg = document.querySelector('textarea[name="msg"]');
  const reference = 'I like the ' + projects[cur].name + ' design. ';
  if (!msg.value || msg.value === msg.dataset.reference) {
    msg.value = reference;
    msg.dataset.reference = reference;
  }
  dlg.close();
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
