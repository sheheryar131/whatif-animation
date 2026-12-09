import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const W=540,H=960;
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(W,H);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.3;document.body.appendChild(renderer.domElement);
const scene=new THREE.Scene();scene.background=new THREE.Color(0x142337);scene.fog=new THREE.FogExp2(0x142337,.031);
const camera=new THREE.PerspectiveCamera(47,W/H,.1,120);
scene.add(new THREE.HemisphereLight(0x9dc7ff,0x302014,2.1));
const moon=new THREE.DirectionalLight(0xb8d6ff,3.1);moon.position.set(-7,12,4);moon.castShadow=true;moon.shadow.mapSize.set(1024,1024);Object.assign(moon.shadow.camera,{left:-12,right:12,top:12,bottom:-12});scene.add(moon);
const warm=new THREE.PointLight(0xff922d,95,28,2);warm.position.set(3,4,-4);scene.add(warm);
const rim=new THREE.PointLight(0x3bbcff,65,18,2);rim.position.set(-4,3,0);scene.add(rim);
const material=(c,r=.75,e=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,emissive:e,emissiveIntensity:e?1.5:0});
const asphalt=material(0x253849,.35),sidewalk=material(0x48535e),line=material(0xbaa777),wall=[0x243446,0x3e4854,0x454458,0x2a4547].map(c=>material(c)),lit=material(0xffc985,.5,0xff8730),dark=material(0x152537),blue=material(0x74dbff,.25,0x2288cc);
function box(w,h,d,m,x,y,z){const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;scene.add(o);return o;}
box(13,.25,100,asphalt,0,-.15,-25);for(const s of [-1,1])box(3,.4,100,sidewalk,s*7.6,0,-25);
for(let i=0;i<25;i++)box(.09,.018,1.4,line,0,.01,-i*3+8);
let seed=7;const rand=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
for(let j=0;j<12;j++)for(const s of [-1,1]){const z=5-j*6,h=6+rand()*10,x=s*(11+rand()*2);box(5,h,5,wall[j%4],x,h/2,z);
for(let k=1;k<h-1;k+=1.5)for(let u=-1;u<=1;u++)box(.07,.75,.75,rand()>.38?lit:dark,x-s*2.52,k,z+u*1.4);
if(j%2===0){box(.12,4.5,.12,dark,s*5.8,2.25,z);box(.8,.12,.3,lit,s*5.5,4.45,z);}}
const carMat=material(0xa83f2c,.22);function car(x,z,mat){box(1.8,.72,3.8,mat,x,.6,z);box(1.45,.65,1.95,dark,x,1.22,z-.25);for(const a of [-1,1])for(const b of [-1,1]){const wheel=new THREE.Mesh(new THREE.CylinderGeometry(.37,.37,.23,20),dark);wheel.rotation.z=Math.PI/2;wheel.position.set(x+a*.93,.42,z+b*1.15);scene.add(wheel);}for(const a of [-1,1])box(.43,.2,.07,lit,x+a*.56,.64,z+1.92);}
car(-2.8,-5,carMat);car(2.9,-13,material(0x3d8096,.22));
const drops=new THREE.InstancedMesh(new THREE.SphereGeometry(.035,8,6),new THREE.MeshStandardMaterial({color:0x99ddff,metalness:.3,roughness:.15,transparent:true,opacity:.72}),650);
const dummy=new THREE.Object3D(),positions=[];for(let i=0;i<650;i++){positions.push([(rand()-.5)*15,rand()*8,-rand()*34+5]);}scene.add(drops);
const portal=new THREE.Mesh(new THREE.TorusGeometry(1.55,.065,12,96),blue);portal.position.set(0,2,-20);scene.add(portal);
const glow=new THREE.PointLight(0x3bcaff,55,12);glow.position.copy(portal.position);scene.add(glow);
const clock=new THREE.Group();const face=new THREE.Mesh(new THREE.CylinderGeometry(1.2,1.2,.12,64),material(0xe7d9b8));face.rotation.x=Math.PI/2;clock.add(face);const border=new THREE.Mesh(new THREE.TorusGeometry(1.18,.055,12,64),dark);border.position.z=.08;clock.add(border);for(let i=0;i<12;i++){const tick=new THREE.Mesh(new THREE.BoxGeometry(.04,.15,.025),dark);tick.position.set(Math.sin(i*Math.PI/6)*.98,Math.cos(i*Math.PI/6)*.98,.085);tick.rotation.z=-i*Math.PI/6;clock.add(tick);}
function hand(len,w){const pivot=new THREE.Group(),m=new THREE.Mesh(new THREE.BoxGeometry(w,len,.035),dark);m.position.set(0,len/2,.1);pivot.add(m);clock.add(pivot);return pivot;}
const min=hand(.8,.045),hour=hand(.52,.07),sec=hand(.9,.025);hour.rotation.z=-.8;min.rotation.z=-2.1;clock.position.set(-5.9,3.4,1);clock.rotation.y=Math.PI/2;scene.add(clock);
const loader=new GLTFLoader();
const [gltf,watchGltf]=await Promise.all([
  loader.loadAsync('./robot.glb'),
  loader.loadAsync('../assets/polyhaven/pocket_watch_gltf/pocket_watch_1k.gltf')
]);
const pocketWatch=watchGltf.scene;pocketWatch.name='Poly Haven Pocket Watch';pocketWatch.scale.setScalar(24);pocketWatch.rotation.x=Math.PI/2;pocketWatch.position.set(-1.65,3.1,-19.1);pocketWatch.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});scene.add(pocketWatch);
const actor=gltf.scene;scene.add(actor);actor.scale.setScalar(.64);actor.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});const mixer=new THREE.AnimationMixer(actor);
const clips=Object.fromEntries(gltf.animations.map(c=>[c.name.toLowerCase(),c]));let active='';function pose(name,t){const clip=clips[name]||clips.idle||gltf.animations[0];if(!clip)return;if(active!==clip.name){mixer.stopAllAction();mixer.clipAction(clip).play();active=clip.name;}mixer.setTime(t);}
const v=(a,b,c)=>new THREE.Vector3(a,b,c);const lerp=THREE.MathUtils.lerp;
const caption=document.getElementById('caption');
const titleSpans=[[0,.27,'WHAT IF TIME STOPPED?'],[.27,.50,'THE RAIN FROZE IN MID-AIR'],[.50,.76,'THE CITY HELD ITS BREATH'],[.76,.84,'A SIGNAL STILL GLOWED'],[.84,1,'WOULD YOU STEP THROUGH?']];
window.draw=(t,duration)=>{const f=t/duration;const frozen=f>.18;for(let i=0;i<positions.length;i++){const [x,y,z]=positions[i];dummy.position.set(x,(y-(frozen?duration*.18:t)*3+80)%8,z);dummy.scale.set(1,frozen?1:4,1);dummy.updateMatrix();drops.setMatrixAt(i,dummy.matrix);}drops.instanceMatrix.needsUpdate=true;sec.rotation.z=-Math.min(t,duration*.18)*5.8;
const title=titleSpans.find(([,end])=>f<end)||titleSpans.at(-1);caption.textContent=title[2];const local=(f-title[0])/(title[1]-title[0]);caption.style.opacity=String(Math.min(1,local*6,(1-local)*6));
let eye,target;
if(f<.18){const k=f/.18;actor.position.set(-2,0,0);actor.rotation.y=.4;pose('idle',t);eye=v(-2.1,1.8,lerp(3.8,2.2,k));target=v(-2,1.3,0);}
else if(f<.40){const k=(f-.18)/.22;actor.position.set(-1.3,0,-1-k*3);actor.rotation.y=Math.PI;pose('walking',t);eye=v(lerp(3.5,2.7,k),2.6,lerp(4,0,k));target=v(-.8,1,-3-k*2);}
else if(f<.63){const k=(f-.40)/.23;actor.position.set(0,0,-6);actor.rotation.y=lerp(.1,-.55,k);pose('idle',t);eye=v(lerp(-2.7,1.4,k),1.75,lerp(-3,-3.6,k));target=v(0,1.15,-6);}
else if(f<.83){const k=(f-.63)/.20;actor.position.set(0,0,lerp(-7,-15,k));actor.rotation.y=Math.PI;pose('running',t);eye=v(2.5,2.8,actor.position.z+5);target=v(0,1.6,actor.position.z-3);}
else{const k=(f-.83)/.17;actor.position.set(0,0,-17);actor.rotation.y=Math.PI;pose('idle',t);eye=v(lerp(3,1,k),lerp(3,2,k),-13-k);target=v(0,1.8,-20);portal.scale.setScalar(1+.10*Math.sin(t*5));pocketWatch.position.y=3.1+.045*Math.sin(t*2.1);pocketWatch.rotation.z=.035*Math.sin(t*1.7);}
camera.position.copy(eye);camera.lookAt(target);renderer.render(scene,camera);};
window.draw(0,15);window.ready=true;

