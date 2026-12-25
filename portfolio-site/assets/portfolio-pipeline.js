import * as THREE from "./vendor/three.module.min.js";
export function createFrameGeometry(host,record) {
  const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:"low-power"});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setClearColor(0x101d37);
  const scene=new THREE.Scene();
  const camera=new THREE.OrthographicCamera(-5,5,3,-3,.1,50);
  camera.position.set(4.8,5.7,9);camera.lookAt(0,0,0);
  const base=new THREE.Mesh(new THREE.PlaneGeometry(8,4.5),new THREE.MeshBasicMaterial({color:0x294775,side:THREE.DoubleSide}));scene.add(base);
  const outline=(w,h,color)=>{const g=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-w/2,-h/2,0),new THREE.Vector3(w/2,-h/2,0),new THREE.Vector3(w/2,h/2,0),new THREE.Vector3(-w/2,h/2,0),new THREE.Vector3(-w/2,-h/2,0)]);return new THREE.Line(g,new THREE.LineBasicMaterial({color}));};
  const border=outline(8,4.5,0x9abaff);border.position.z=.01;scene.add(border);
  const gridPoints=[];for(let x=-4;x<=4;x++)gridPoints.push(new THREE.Vector3(x,-2.25,.02),new THREE.Vector3(x,2.25,.02));
  for(let y=-2.25;y<=2.25;y+=.75)gridPoints.push(new THREE.Vector3(-4,y,.02),new THREE.Vector3(4,y,.02));
  const grid=new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(gridPoints),new THREE.LineBasicMaterial({color:0x5e79b3}));scene.add(grid);
  const crop=outline(1,4.5,0xb8d1ff);crop.position.z=.09;scene.add(crop);
  const pane=new THREE.Mesh(new THREE.PlaneGeometry(1,4.5),new THREE.MeshBasicMaterial({color:0x82abff,transparent:true,opacity:.16,side:THREE.DoubleSide}));pane.position.z=.08;scene.add(pane);
  host.append(renderer.domElement);
  function draw(){const w=Math.max(host.clientWidth,1),h=Math.max(host.clientHeight,220);renderer.setSize(w,h,false);const a=w/h;const half=Math.max(3.4,4.8/a);camera.left=-half*a;camera.right=half*a;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();renderer.render(scene,camera);}
  function update(r){const span=r.wide?8:8*.3164;const c=r.wide?0:Math.max(-4+span/2,Math.min(4-span/2,r.tx*8-4));crop.scale.x=span;pane.scale.x=span;pane.position.x=c;crop.position.x=c;draw();}
  const observer=new ResizeObserver(draw);observer.observe(host);update(record);
  return {update,dispose(){observer.disconnect();scene.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){const ms=Array.isArray(o.material)?o.material:[o.material];ms.forEach(m=>m.dispose());}});renderer.dispose();renderer.forceContextLoss();renderer.domElement.remove();}};
}