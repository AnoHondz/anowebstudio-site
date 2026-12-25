/* One short GSAP introduction, never a required visibility state. Three.js is lazy and opt-in. */
(function () {
  "use strict";
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  if (window.gsap && !reduced.matches) {
    window.gsap.fromTo(".hero-copy > .eyebrow, .hero-copy > .nameplate, .hero-copy > .bio, .hero-copy > .availability, .hero-copy > .hero-actions",
      {y:10,opacity:.6}, {y:0,opacity:1,duration:.55,stagger:.045,ease:"power2.out",clearProps:"transform,opacity"});
    window.gsap.fromTo(".hero-visual",{y:8,opacity:.7},{y:0,opacity:1,duration:.7,ease:"power2.out",clearProps:"transform,opacity"});
    reduced.addEventListener?.("change",e=>{ if(e.matches){ window.gsap.killTweensOf(".hero-copy > *, .hero-visual");window.gsap.set(".hero-copy > *, .hero-visual",{clearProps:"transform,opacity"}); } });
  }
  const button=document.querySelector("[data-load-pipeline]");
  const status=document.querySelector("[data-pipeline-status]");
  const target=document.querySelector("[data-pipeline-stage]");
  const fallback=document.querySelector(".pipeline-fallback");
  if(!button||!status||!target||!fallback) return;
  let cleanup=null,loader=null;
  button.addEventListener("click",async()=>{
    if(cleanup){ cleanup();cleanup=null;target.hidden=true;fallback.hidden=false;button.textContent="Explore in 3D";status.textContent="Showing the static workflow.";return; }
    button.disabled=true;status.textContent="Loading the 3D diagram...";
    try{
      if(!loader) loader=import("/assets/portfolio-pipeline.js?v=1225");
      const {createPipeline}=await loader;
      target.hidden=false;
      fallback.hidden=true;
      cleanup=createPipeline(target);
      button.textContent="Return to static diagram";
      status.textContent="3D workflow loaded. The four stages are listed beside the scene.";
    }catch(error){
      target.hidden=true;fallback.hidden=false;status.textContent="3D is unavailable on this device; the complete static diagram remains visible.";loader=null;
    }finally{button.disabled=false;}
  });
})();