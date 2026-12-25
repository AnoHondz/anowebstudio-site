/* Signature hero entrance + actual recorded shot-feature geometry. Static HTML stays readable. */
(function(){
 "use strict";
 const reduced=matchMedia("(prefers-reduced-motion: reduce)");
 const intro=".identity-note, .hero-copy > .nameplate, .hero-copy > .bio, .hero-copy > .availability, .hero-copy > .hero-actions, .evidence-deck";
 if(window.gsap&&!reduced.matches) {
   window.gsap.fromTo(intro,{y:9,opacity:.75},{y:0,opacity:1,duration:.52,stagger:.045,ease:"power2.out",clearProps:"transform,opacity"});
   window.gsap.fromTo(".signal-image img",{scale:1.025,opacity:.65},{scale:1,opacity:1,duration:.65,ease:"power2.out",clearProps:"transform,opacity"});
   window.gsap.fromTo(".signal-caption strong",{y:7,opacity:.7},{y:0,opacity:1,duration:.45,delay:.23,ease:"power2.out",clearProps:"transform,opacity"});
 }
 // Stable frame aspect ratio; never blank the current view while decoding the next poster.
 const modes={
  raw:{src:"/assets/media/fr-raw-poster.jpg",alt:"Original licensed Pexels basketball frame",label:"PEXELS / ORIGINAL INPUT"},
  tracked:{src:"/assets/media/fr-cv-poster.jpg",alt:"Film Room output with detected basketball players and track IDs",label:"PEXELS / TRACKED OUTPUT"},
  vertical:{src:"/assets/media/fr-reframe-poster.jpg",alt:"Content Studio vertical reframed basketball footage",label:"PEXELS / VERTICAL REFRAME"}
 };
 const stage=document.querySelector(".signal-image");
 const modeButtons=[...document.querySelectorAll("[data-evidence-mode]")];
 const evidenceLabel=document.querySelector("[data-evidence-label]");
 const evidenceStatus=document.querySelector("[data-evidence-status]");
 if(stage && modeButtons.length && evidenceLabel && evidenceStatus){
  let shown=stage.querySelector("img.evidence-frame"),serial=0;
  modeButtons.forEach(b=>b.addEventListener("click",async()=>{
   if(b.getAttribute("aria-pressed")==="true")return;
   const mode=modes[b.dataset.evidenceMode],id=++serial,next=new Image();
   if(!mode)return;
   next.className="evidence-frame";next.alt=mode.alt;next.decoding="async";next.src=mode.src;
   try{await next.decode();}catch(e){if(id===serial)evidenceStatus.textContent="This view could not be loaded; the last frame remains visible.";return;}
   if(id!==serial)return;
   const old=shown;
   if(window.gsap)window.gsap.killTweensOf(stage.querySelectorAll("img.evidence-frame"));
   [...stage.querySelectorAll("img.evidence-frame")].forEach(img=>{if(img!==old)img.remove();});
   if(old)old.style.opacity="1";
   stage.insertBefore(next,evidenceLabel);shown=next;
   if(window.gsap&&!reduced.matches){window.gsap.fromTo(next,{opacity:0},{opacity:1,duration:.28,ease:"power1.inOut",onComplete:()=>{if(old&&old!==shown)old.remove();}});}
   else if(old)old.remove();
   evidenceLabel.textContent=mode.label;evidenceStatus.textContent=mode.alt;
   modeButtons.forEach(x=>x.setAttribute("aria-pressed",x===b?"true":"false"));
  }));
  reduced.addEventListener?.("change",e=>{if(e.matches&&shown){if(window.gsap)window.gsap.killTweensOf(stage.querySelectorAll("img.evidence-frame"));shown.style.opacity="1";[...stage.querySelectorAll("img.evidence-frame")].forEach(img=>{if(img!==shown)img.remove();});}});
 }
 const preview=document.querySelector(".signal-preview");if(preview){preview.addEventListener("toggle",()=>{if(!preview.open)preview.querySelector("video")?.pause();});}
 const button=document.querySelector("[data-load-pipeline]");
 const status=document.querySelector("[data-pipeline-status]");
 const target=document.querySelector("[data-pipeline-stage]");
 const fallback=document.querySelector(".pipeline-fallback");
 const cases=[...document.querySelectorAll("[data-frame-case]")];
 const crop=document.querySelector(".frame-crop");
 const axis=document.querySelector(".frame-axis");
 if(!button||!status||!target||!fallback||!crop||!axis||!cases.length)return;
 let renderer=null,loader=null,current=null;
 function read(b){return {shot:+b.dataset.frameCase,tx:+b.dataset.tx,floor:+b.dataset.floor,person:+b.dataset.person,wide:b.dataset.wide==="true"};}
 function apply(b){
   current=read(b);cases.forEach(x=>x.setAttribute("aria-pressed",x===b?"true":"false"));
   const width=current.wide?638:202.5;const center=current.wide?320:Math.max(width/2,Math.min(640-width/2,current.tx*640));
   const x=center-width/2;
   if(window.gsap&&!reduced.matches){
      window.gsap.to(crop,{attr:{x,width},duration:.35,ease:"power2.out"});
      window.gsap.to(axis,{attr:{d:"M"+center+" 16V344"},duration:.25,ease:"power2.out"});
   }else{crop.setAttribute("x",x);crop.setAttribute("width",width);axis.setAttribute("d","M"+center+" 16V344");}
   document.querySelector("[data-frame-center]").textContent=(current.tx*100).toFixed(1)+"%";
   document.querySelector("[data-frame-floor]").textContent=(current.floor*100).toFixed(1)+"%";
   document.querySelector("[data-frame-decision]").textContent=current.wide?"Preserve wide source":"Vertical crop candidate";
   if(renderer) renderer.update(current);
 }
 cases.forEach(x=>x.addEventListener("click",()=>apply(x)));
 apply(cases[0]);
 reduced.addEventListener?.("change",e=>{if(e.matches&&window.gsap){window.gsap.killTweensOf(intro+", .signal-image img, .signal-caption strong, .frame-crop, .frame-axis");window.gsap.set(intro+", .signal-image img, .signal-caption strong",{clearProps:"opacity,transform"});apply(cases.find(x=>x.getAttribute("aria-pressed")==="true")||cases[0]);}});
 button.addEventListener("click",async()=>{
   if(renderer){renderer.dispose();renderer=null;target.hidden=true;fallback.hidden=false;button.textContent="Explore geometry in 3D";status.textContent="Showing the recorded-feature schematic.";return;}
   button.disabled=true;status.textContent="Loading frame geometry...";
   try{
    if(!loader)loader=import("/assets/portfolio-pipeline.js?v=1225d");
    const {createFrameGeometry}=await loader;
    target.hidden=false;fallback.hidden=true;
    renderer=createFrameGeometry(target,current);
    button.textContent="Return to static diagram";status.textContent="3D view of source frame and crop geometry. Change the recorded shot above.";
   }catch(error){target.hidden=true;fallback.hidden=false;status.textContent="3D is unavailable on this device; the schematic and actual scalar features remain available.";loader=null;}
   finally{button.disabled=false;}
 });
})();