/* GSAP gives immediate visual feedback without changing metrics, labels or navigation. */
(function(){
  "use strict";
  const reduced=matchMedia("(prefers-reduced-motion:reduce)");
  if(!window.gsap||reduced.matches) return;
  const intro=".study-lead > .cs-brand, .study-lead > h1, .study-lead > .lede, .study-lead > .tags, .cs-visual, .cs-show";
  const tl=window.gsap.fromTo(intro,{y:10,opacity:.7},{y:0,opacity:1,duration:.5,stagger:.045,ease:"power2.out",clearProps:"transform,opacity"});
  document.addEventListener("click",e=>{
    if(reduced.matches) return;
    const node=e.target.closest(".arch .node");
    if(!node) return;
    const panel=node.closest(".arch")?.querySelector(".detail");
    if(panel) window.gsap.fromTo(panel,{opacity:.65,y:3},{opacity:1,y:0,duration:.22,ease:"power1.out",clearProps:"transform,opacity"});
  });
  reduced.addEventListener?.("change",e=>{if(e.matches){tl.kill();window.gsap.killTweensOf(".detail");window.gsap.set(intro+", .detail",{clearProps:"opacity,transform"});}});
})();