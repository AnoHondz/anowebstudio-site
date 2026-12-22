const $ = id => document.getElementById(id);
const mobileHeight = {
  "cultured-crowns": 20592,
  "okovanggoai": 16077,
  "phone-depot": 26964,
  "ciao-capri": 16557,
  "edwards-catering": 15825,
  "hot-house-yoga": 25185,
  "mynd": 24987,
  "onyx-skin": 19794
};
const WORK = [
  {id:'cultured-crowns', name:'Cultured Crowns Studio', type:'Beauty studio', group:'Beauty', note:'A lookbook leads visitors from hair, nails and lashes to pricing and online booking.'},
  {id:'phone-depot',name:'Phone Depot',type:'Retail',group:'Retail', note:'A bilingual storefront puts phones, repair options and prepaid plans in one place.'},
  {id:'okovanggoai',name:'Okovanggo AI',type:'Technology',group:'Technology', note:'Three product pages give each AI platform its own introduction.'},
  {id:'ciao-capri', name:'Ciao Capri', type:'Italian restaurant', group:'Food', note:'A storefront photo sets the scene with a direct link to call the restaurant.'},
  {id:'edwards-catering', name:'Edwards Catering', type:'Family catering', group:'Food', note:'Event photography and a clear contact option help families plan a catered gathering.'},
  {id:'hot-house-yoga', name:'Hot House Yoga', type:'Hot yoga studio', group:'Wellness', note:'An introductory offer gives first-time visitors a clear place to start.'},
  {id:'mynd', name:'MYND Conservatory', type:'Yoga and movement studio', group:'Wellness', note:'A class booking link sits above the fold on a calm, earth-toned homepage.'},
  {id:'onyx-skin', name:'Onyx Skin Oasis', type:'Skincare studio', group:'Beauty', note:'Clients can call or book a skincare appointment directly from the homepage.'},
];


const industry = $('industry');
const grid = $('grid');
const moreWork = $('more-work');
const narrow = matchMedia('(max-width:630px)');
let list = WORK;
let expanded = false;
for (const group of new Set(WORK.map(w => w.group))) {
  industry.add(new Option(group, group));
}
function renderProjects() {
  const limit = narrow.matches ? 2 : 4;
  const subset = expanded ? list : list.slice(0, limit);
  grid.innerHTML = subset.map((w,i) => `
    <button class="card" data-id="${w.id}" aria-label="Open ${w.name} preview" aria-haspopup="dialog">
      <span class="frame">
        <img class="site-shot" src="work/${w.id}-hero.webp" width="1440" height="900" loading="${i < 2 ? 'eager' : 'lazy'}" alt="">
        <img class="phone-shot" src="work/${w.id}-phone.webp" width="390" height="844" loading="lazy" alt="">
      </span>
      <span class="project-title">${w.name}<svg class="ico" aria-hidden="true"><use href="#i-arrow-up-right"/></svg></span>
      <span class="meta">${w.type}</span>
    </button>`).join('');
  moreWork.hidden = list.length <= limit;
  moreWork.setAttribute('aria-expanded', String(expanded));
  moreWork.textContent = expanded ? 'Show fewer designs' : 'Show all ' + list.length + ' designs';
}
industry.onchange = () => {
  list = WORK.filter(w => industry.value === 'All' || industry.value === w.group);
  expanded = false;
  renderProjects();
};
moreWork.onclick = () => {
  const firstNew = grid.childElementCount;
  expanded = !expanded;
  renderProjects();
  if (expanded) grid.children[firstNew]?.focus();
  else $('work').scrollIntoView();
};
narrow.addEventListener('change', renderProjects);
renderProjects();

const menu = document.querySelector('.menu');
const mobileNav = matchMedia('(max-width:920px)');
mobileNav.addEventListener('change', () => toggle(false));
function toggle(open) {
  menu.setAttribute('aria-expanded',open);
  $('nav').classList.toggle('open',open);
}
menu.onclick = () => {
  const open = !$('nav').classList.contains('open');
  toggle(open);
  if (open) $('nav').querySelector('a').focus({preventScroll:true});
};
document.querySelector('header').addEventListener('click',e=>{if(e.target.closest('a'))toggle(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && $('nav').classList.contains('open')){toggle(false);menu.focus()}});
let projects = WORK;
// ---- full-page viewer ----
const dlg = document.getElementById('viewer'), pages = $('v-pages'), vBody = document.getElementById('v-body');
let cur = 0, mode = 'desk', viewerOpener = null, viewerDestination = null;
function show(i){
  cur = (i + projects.length) % projects.length; const w = projects[cur];
  document.getElementById('v-title').textContent = w.name;
  $('brief-text').textContent = w.note;
  for (const id of ['v-next','v-prev']) $(id).hidden = projects.length < 2;
  if(mode === 'try'){ renderDemo(w); vBody.scrollTop=0; return; }
  const mobile = mode === 'mob';
  const height = mobile ? mobileHeight[w.id] : 0;
  const strips = mobile ? Math.ceil(height / 3168) : 1;
  const images = Array.from({length: strips}, (_, index) => {
    const img = new Image();
    if (!index) img.id = 'v-img';
    img.alt = index ? '' : w.name + (mobile ? ' phone preview' : ' desktop preview');
    if (mobile) {
      img.width = 1170;
      img.height = Math.min(3168, height - index * 3168);
      img.loading = index > 0 ? 'lazy' : 'eager';
    }
    img.decoding = 'async';
    img.onerror = () => {
      if (img.parentNode !== pages) return;
      const fallback = new Image();
      fallback.alt = w.name + ' preview';
      fallback.src = 'work/' + w.id + (mobile ? '-phonepage.webp' : '-hero.webp');
      pages.replaceChildren(fallback);
    };
    img.src = mobile ? 'work/mobile/' + w.id + '-' + index + '.webp' : 'work/' + w.id + '-page.webp';
    return img;
  });
  pages.replaceChildren(...images);
  vBody.scrollTop = 0;
}
function setMode(m){
  if (dlg.open && m === mode) return;
  $('v-try').setAttribute('aria-pressed',m === 'try');
  mode = m; vBody.className = 'v-body ' + m;
  document.getElementById('v-desk').setAttribute('aria-pressed', m === 'desk');
  document.getElementById('v-mob').setAttribute('aria-pressed', m === 'mob');
  show(cur);
}

function openProject(items,i,opener) {
  viewerOpener = opener;
  viewerDestination = null;
  projects = items;
  cur = i;
  setMode(narrow.matches ? 'mob' : 'desk');
  dlg.showModal();
  $('v-close').focus({preventScroll:true});
  vBody.scrollTop = 0;
}
grid.onclick = e => {
  const target = e.target.closest('[data-id]');
  if (target) openProject(list,list.findIndex(w=>w.id===target.dataset.id),target);
};
$('v-try').onclick = () => setMode('try');
$('inquire').onclick = () => {
  const msg = document.querySelector('textarea[name="msg"]');
  const reference = 'I like the ' + projects[cur].name + ' design. ';
  if (!msg.value || msg.value === msg.dataset.reference) {
    msg.value = reference;
    msg.dataset.reference = reference;
  }
  chosenDesign = projects[cur].name;
  updateSummary();
  viewerDestination = $('form');
  dlg.close();
};

document.getElementById('v-desk').onclick = () => setMode('desk');
document.getElementById('v-mob').onclick = () => setMode('mob');
document.getElementById('v-prev').onclick = () => show(cur - 1);
document.getElementById('v-next').onclick = () => show(cur + 1);
document.getElementById('v-close').onclick = () => dlg.close();

dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
dlg.addEventListener('close', () => {
  const target = viewerDestination || viewerOpener;
  if (target && target.isConnected) target.focus({preventScroll:!viewerDestination});
  viewerOpener = viewerDestination = null;
});
dlg.addEventListener('keydown', e => {
  if (e.target.closest('.sample, input, select, textarea') || e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
    e.preventDefault();
    show(cur + (e.key === 'ArrowRight' ? 1 : -1));
  }
});

// ---- small things ----
document.getElementById('yr').textContent = new Date().getFullYear();
document.querySelectorAll('[data-plan]').forEach(a => a.addEventListener('click', () => { document.getElementById('plan').value = a.dataset.plan; updateSummary(); }));
// Contact form: sent to Netlify Forms (which emails it to you). If that isn't available, fall back to the email app.
document.getElementById('form').addEventListener('submit', async e => {
  e.preventDefault();
  if (location.protocol === 'file:' || ['localhost','127.0.0.1','[::1]'].includes(location.hostname)) {
    $('form-note').textContent = 'Local preview only. This form sends requests on the live site.';
    return;
  }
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
    location.href = 'mailto:anowebstudio@gmail.com?subject=' + encodeURIComponent('Free preview: ' + f.get('business')) + '&body=' + encodeURIComponent(body);
    btn.disabled = false; btn.textContent = 'Request my free preview';
    $('form-note').textContent = 'We could not send the form. Send the draft in your email app or contact anowebstudio@gmail.com.';
  }
});
document.addEventListener('click', e => {
  if (!e.target.closest('header')) toggle(false);
});
document.addEventListener('focusin', e => {
  if (!e.target.closest('header')) toggle(false);
});
$('copy').onclick = async () => {
  const address = document.querySelector('.direct .email').textContent.trim();
  try {
    await navigator.clipboard.writeText(address);
    $('copied').textContent = 'Email copied';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(document.querySelector('.direct .email'));
    const selection = getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    $('copied').textContent = 'Email selected. Use Copy to save it.';
  }
};

// Change projects on deliberate horizontal swipes, leaving vertical scrolling and pinch zoom native.
function swipe(element, move) {
  let start = null;
  element.addEventListener('touchstart', e => {
    start = e.touches.length === 1 ? e.touches[0] : null;
  }, {passive:true});
  element.addEventListener('touchcancel', () => start = null);
  element.addEventListener('touchend', e => {
    if (!start || e.touches.length || window.visualViewport?.scale > 1.01) return;
    const dx = e.changedTouches[0].clientX - start.clientX;
    const dy = e.changedTouches[0].clientY - start.clientY;
    start = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > 2 * Math.abs(dy)) move(dx < 0 ? 1 : -1);
  }, {passive:true});
}

swipe(vBody, delta => { if (mode !== 'try' && projects.length > 1) show(cur + delta); });

// Small, local examples. No reservations, orders or messages leave this panel.
const examples = {
 'cultured-crowns':['Choose a service','View appointment',['Hair','Sew-in','$250+','Includes a wash, steam treatment, braid-down and styling.'],['Nails','Medium Gel X','$80','Allow 65 minutes. Nail art is extra.'],['Lashes','Lash lift','$50','See the chosen service and price before booking.']],
 'phone-depot':['Compare phones','Draft stock check',['Samsung','Galaxy A16','$179','256 GB · Simple Mobile'],['iPhone','iPhone 12','$275','Unlocked'],['Under $250','iPhone 11','$225','64 GB · T-Mobile']],
 'okovanggoai':['Explore the studio','View project brief',['Finance','NEXUS','Payments','Multi-currency wallets and transfers.'],['Music','AURA X','Audio AI','Music generation with a focus on Amapiano.'],['Publishing','LIQUID','Nonfiction','A book about building African economies.']],
 'ciao-capri':['Browse the menu','Add to sample order',['Starters','Bruschetta','Antipasti','Tomato, basil and garlic.'],['Pasta','Spaghetti pomodoro','Pasta','San Marzano tomatoes and fresh basil.'],['Dessert','Tiramisu','Dolci','Finish dinner with an Italian classic.']],
 'edwards-catering':['Plan an event','Preview quote request',['Wedding','Wedding reception','Dinner','Choose a guest count to start a catering inquiry.'],['Work','Company event','Lunch','Estimate the number of colleagues attending.'],['Party','Birthday party','Buffet','Include the whole guest list in one request.']],
 'hot-house-yoga':['Find a yoga pass','Review pass',['First visit','Intro pass','$37','30 days of unlimited yoga.'],['Annual','Unlimited yoga','$1,788','A full year of classes.']],
 'mynd':['Build a class request','Review class request',['Yoga','Yoga session','Flow','Select a preferred time to try a class.'],['Movement','Movement session','Move','Choose a time to explore a movement class.'],['Meditation','Meditation session','Pause','Choose your preferred time for guided practice.']],
 'onyx-skin':['Pick a treatment','Review treatment',['Massage','Swedish massage','60 min','A full hour for your massage.'],['Face','Express facial','Facial','A shorter skincare visit.'],['Body','Body scrub','Body care','Select a treatment to preview your visit.']]
};
function renderDemo(w) {
 const [heading,action,...options]=examples[w.id];
 const sample=document.createElement('div');
 sample.className='sample';
 sample.innerHTML=`<div class="sample-picture"><img alt="${w.name} homepage" src="work/${w.id}-hero.webp"></div>
 <div class="experience"><small>Interactive example</small><h4>${heading}</h4>
 <div class="options" role="group" aria-label="${heading}">${options.map(([name],i)=>`<button data-option="${i}">${name}</button>`).join('')}</div>
 <div class="selection" aria-live="polite"></div>
 <p class="demo-note">Sample details only. No order, payment or booking is made.</p></div>`;
 pages.replaceChildren(sample);
 const panel=sample.querySelector('.selection');
 const choices=[...sample.querySelectorAll('[data-option]')];
 function select(i){
  const [,name,value,desc]=options[i];
  choices.forEach((el,j)=>el.setAttribute('aria-pressed',j===i));
  const extra=w.id==='edwards-catering'?'<label>Guests<input type="number" value="50" min="1" max="9999" required></label>':
    w.id==='mynd'?'<label>Preferred time<select><option>Morning</option><option>Afternoon</option><option>Evening</option></select></label>':'';
  panel.innerHTML=`<div class="item"><strong>${name}</strong><b>${value}</b></div><p>${desc}</p>${extra}<button class="sample-action">${action} →</button>`;
  panel.querySelector('button').onclick=()=>{
   const field=panel.querySelector('input,select');
   if(field && !field.reportValidity())return;
   let detail=name+' · '+value;
   if(w.id==='edwards-catering')detail='Please quote a '+name.toLowerCase()+' for '+field.value+' guests.';
   if(w.id==='mynd')detail=name+' · '+field.value+' preferred';
   if(w.id==='phone-depot')detail='Hi, is the '+name+' listed at '+value+' still available?';
   if(w.id==='okovanggoai')detail=name+' · '+desc;
   if(w.id==='ciao-capri')detail='1 × '+name+' · Pickup';
   panel.innerHTML='<strong>Demo summary</strong><p></p><button class="sample-action">Change selection</button>';
   panel.querySelector('p').textContent=detail;
   panel.querySelector('button').onclick=()=>{select(i);choices[i].focus({preventScroll:true})};
   panel.querySelector('button').focus({preventScroll:true});
  };
 }
 choices.forEach((btn,i)=>btn.onclick=()=>select(i));
 select(0);
}


const choices = [...document.querySelectorAll('[data-choice]')];
const packages = [...document.querySelectorAll('.plan details')];
function syncChoice() {
  choices.forEach((choice,i) => choice.setAttribute('aria-pressed', String(packages[i].open)));
}
packages.forEach(panel => panel.addEventListener('toggle', syncChoice));
choices.forEach((choice,index) => choice.onclick = () => {
  packages.forEach((panel,i) => panel.open = i === index);
  syncChoice();
  if (narrow.matches) packages[index].scrollIntoView({block:'nearest'});
});
syncChoice();
let chosenDesign='';
function updateSummary(){
 const plan=$('plan').value;
 const summary=$('summary');
 summary.textContent=[chosenDesign,plan!=='Not sure yet'?plan+' package':''].filter(Boolean).join(' · ');
 summary.hidden=!summary.textContent;
}
$('plan').onchange=updateSummary;
