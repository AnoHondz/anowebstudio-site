import * as THREE from "./vendor/three.module.min.js";
export function createPipeline(host) {
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:"low-power"});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  renderer.setClearColor(0xe4ebe4);
  const camera=new THREE.OrthographicCamera(-4.6,4.6,3.3,-3.3,.1,50);
  const scene=new THREE.Scene();
  camera.position.set(7,8.5,10);
  camera.lookAt(0,0,0);
  scene.add(new THREE.HemisphereLight(0xffffff,0x647568,2.5));
  const key=new THREE.DirectionalLight(0xffffff,2);key.position.set(4,8,3);scene.add(key);
  const stages=[[-2.75,.25,-.3],[-.92,.55,-.3],[.92,.85,-.3],[2.75,1.15,-.3]];
  const geo=new THREE.BoxGeometry(1.18,.66,1.18);
  const colors=[0xb7cabd,0x7fae9b,0x4d8e7b,0x15594d];
  const mats=colors.map(color=>new THREE.MeshStandardMaterial({color,roughness:.68,metalness:.12}));
  const floor=new THREE.GridHelper(8,16,0xa5b9ab,0xc0cec0);floor.position.y=-.45;scene.add(floor);
  const edgeMaterial=new THREE.LineBasicMaterial({color:0x245a46});
  const edgeGeo=new THREE.EdgesGeometry(geo);
  stages.forEach((point,i)=>{
    const box=new THREE.Mesh(geo,mats[i]);box.position.set(...point);scene.add(box);
    const edge=new THREE.LineSegments(edgeGeo,edgeMaterial);edge.position.copy(box.position);scene.add(edge);
  });
  const connectors=[];const lineMat=new THREE.LineBasicMaterial({color:0x285f4c});
  for(let i=0;i<stages.length-1;i++){
    const a=stages[i],b=stages[i+1];
    const points=[new THREE.Vector3(a[0]+.62,a[1],a[2]),new THREE.Vector3(b[0]-.62,b[1],b[2])];
    const lineGeo=new THREE.BufferGeometry().setFromPoints(points);connectors.push(lineGeo);scene.add(new THREE.Line(lineGeo,lineMat));
  }
  host.append(renderer.domElement);
  function draw(){
    const w=Math.max(1,host.clientWidth),h=Math.max(220,host.clientHeight);
    renderer.setSize(w,h,false);
    const aspect=w/h;const half=Math.max(3.15,4.5/aspect);
    camera.left=-half*aspect;camera.right=half*aspect;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();
    renderer.render(scene,camera);
  }
  const observer=new ResizeObserver(draw);observer.observe(host);draw();
  return ()=>{observer.disconnect();renderer.dispose();renderer.forceContextLoss();renderer.domElement.remove();
    geo.dispose();edgeGeo.dispose();edgeMaterial.dispose();lineMat.dispose();connectors.forEach(g=>g.dispose());mats.forEach(m=>m.dispose());floor.geometry.dispose();floor.material.dispose();};
}