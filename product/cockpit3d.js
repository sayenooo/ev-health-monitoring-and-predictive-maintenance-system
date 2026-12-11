/* Original procedural EV geometry. SVG and WebGL renderers; no OEM dimensions. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./vehicle.js"));else root.HealthCarCockpit3D=factory(root.HealthCarVehicle)})(typeof globalThis!=="undefined"?globalThis:this,function(V){
const MODES=["exterior","xray","systems","top"],keys=Object.keys(V.components);
const finite=Number.isFinite,clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
function loft(rings,color,material){
 const faces=[];
 const points=rings.map(([x,w,low,high])=>[[x,-w*.72,low],[x,-w,low+.20],[x,-w,high-.20],[x,-w*.76,high],[x,w*.76,high],[x,w,high-.20],[x,w,low+.20],[x,w*.72,low]]);
 for(let i=0;i<points.length-1;i++)for(let j=0;j<8;j++){const k=(j+1)%8;faces.push({vertices:[points[i][j],points[i+1][j],points[i+1][k],points[i][k]],key:null,color,material})}
 faces.push({vertices:points[0],key:null,color,material},{vertices:points.at(-1),key:null,color,material});return faces;
}
const shell=loft([[-3.48,.74,.44,1.03],[-3.22,1.17,.36,1.18],[-2.72,1.34,.37,1.30],[-1.75,1.36,.36,1.39],[0,1.37,.35,1.35],[1.7,1.35,.36,1.32],[2.72,1.27,.38,1.19],[3.26,1.02,.45,1.02],[3.48,.62,.53,.90]],"#acbed1","body");
const cabin=loft([[-2.0,.89,1.29,1.49],[-1.25,1.02,1.34,1.93],[-.55,1.02,1.35,2.13],[.42,1.0,1.35,2.12],[1.12,.94,1.33,1.91],[1.94,.78,1.26,1.40]],"#304a63","glass");
const details=[];
for(const side of [-1,1]){
 const y=side*1.365;
 details.push({vertices:[[-1.4,y,.78],[1.55,y,.78],[1.55,y,.80],[-1.4,y,.80]],key:null,color:"#314b60",material:"trim"});
 for(const x of [-.9,.78])details.push({vertices:[[x,y,1.14],[x+.24,y,1.14],[x+.24,y,1.18],[x,y,1.18]],key:null,color:"#263a4f",material:"trim"});
 for(const [x,c] of [[-3.25,"#e3f5ff"],[3.25,"#f27b7b"]])details.push({vertices:[[x,side*.87,1.04],[x,side*1.11,1.07],[x,side*1.04,1.14],[x,side*.81,1.13]],key:null,color:c,material:"light"});
}
const base=V.mesh(false).map(f=>({...f,material:f.key?"system":"chassis"}));
const normal=(v)=>{const [a,b,c]=v,u=b.map((x,i)=>x-a[i]),w=c.map((x,i)=>x-a[i]);return [u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]};
function shade(face){const n=normal(face.vertices),l=Math.hypot(...n)||1;return .56+.44*Math.abs((n[0]*.25-n[1]*.42+n[2]*.87)/l)}
function scene({yaw=-30,tilt=32,zoom=1,mode="xray",selected="battery_v"}={}){
 if(![yaw,tilt,zoom].every(finite)||tilt<10||tilt>75||zoom<.65||zoom>1.35||!MODES.includes(mode)||!keys.includes(selected))throw Error("Invalid cockpit camera");
 if(mode==="top")return [];
 const faces=[];
 for(const f of base){
  if(mode==="exterior"&&f.key)continue;
  const lifted=mode==="systems"&&f.key===selected? .9:0;
  faces.push({...f,vertices:f.vertices.map(([x,y,z])=>[x,y,z+lifted]),opacity:f.key?(f.key===selected?1:.48):1});
 }
 if(mode!=="systems"){for(const f of [...shell,...cabin,...details])faces.push({...f,opacity:mode==="exterior"?1:f.material==="glass"?.12:f.material==="body"?.17:.5})}
 return faces.map(f=>{const p=f.vertices.map(v=>V.project(v,yaw,tilt,zoom));return {...f,points:p.map(([x,y])=>[x,y+46]),depths:p.map(v=>v[2]),depth:p.reduce((n,v)=>n+v[2],0)/p.length,shade:shade(f)}}).sort((a,b)=>a.depth-b.depth);
}
function mount(doc,onSelect){
 const $=id=>doc.getElementById(id),svg=$("cockpit3d"),root=$("cockpit-mesh"),canvas=$("cockpit-gpu"),GPU=globalThis.HealthCarCockpitGPU,ns="http://www.w3.org/2000/svg";let selected="battery_v",mode="xray",yaw=-30,tilt=32,zoom=1,drag=null,frame=0,renderer=null,preferred="gpu",faces=[];
 function node(t,a){const n=doc.createElementNS(ns,t);for(const [k,v] of Object.entries(a))n.setAttribute(k,v);return n}
 function fallback(){renderer=null;preferred="svg";$("render-gpu").disabled=true;schedule()}
 try{renderer=GPU.create(canvas,fallback)}catch(e){fallback()}
 function paint(){frame=0;const top=mode==="top";$("topdown-map").toggleAttribute("hidden",!top);for(const b of $("view-modes").children)b.setAttribute("aria-pressed",String(b.dataset.mode===mode));$("rotation").disabled=$("camera-tilt").disabled=$("camera-zoom").disabled=top;if(top){svg.toggleAttribute("hidden",true);canvas.hidden=true;$("render-status").textContent="Top view · SVG";return}faces=scene({yaw,tilt,zoom,mode,selected});if(preferred==="gpu"&&renderer){try{canvas.hidden=false;svg.toggleAttribute("hidden",true);const triangles=renderer.render(faces,selected);$("render-status").textContent="WebGL · "+triangles+" triangles";$("render-status").dataset.renderer="webgl";return}catch(e){fallback()}}canvas.hidden=true;svg.toggleAttribute("hidden",false);$("render-status").dataset.renderer="svg";$("render-status").textContent=renderer?"SVG compatibility mode":"SVG fallback · WebGL unavailable";root.replaceChildren();for(const f of faces){const active=f.key===selected;const p=node("polygon",{points:f.points.map(v=>v.map(x=>x.toFixed(1)).join(",")).join(" "),fill:f.key?(active?"#72d2ff":"#577f9c"):f.color,opacity:f.opacity,stroke:active?"#c5edff":f.material==="glass"?"#708da6":"#283d50","stroke-width":active?1.1:.45,style:"filter:brightness("+f.shade.toFixed(3)+")"});if(f.key){p.dataset.key=f.key;p.style.cursor="pointer"}else if(mode!=="exterior"&&["body","glass","trim","light"].includes(f.material))p.style.pointerEvents="none";root.append(p)}}
 function schedule(){if(!frame)frame=requestAnimationFrame(paint)}
 function sync(){ $("rotation").value=yaw;$("camera-tilt").value=tilt;$("camera-zoom").value=Math.round(zoom*100);schedule()}
 $("render-gpu").onclick=()=>{if(renderer){preferred="gpu";schedule()}};$("render-svg").onclick=()=>{preferred="svg";schedule()};
 for(const b of $("view-modes").children)b.onclick=()=>{mode=b.dataset.mode;schedule()};
 for(const id of ["rotation","camera-tilt","camera-zoom"])$(id).oninput=()=>{yaw=Number($("rotation").value);tilt=Number($("camera-tilt").value);zoom=Number($("camera-zoom").value)/100;schedule()};
 $("camera-reset").onclick=()=>{yaw=-30;tilt=32;zoom=1;sync()};
 for(const surface of [svg,canvas]){surface.addEventListener("pointerdown",e=>{if(e.button!==0)return;let key=e.target.dataset.key;if(surface===canvas){const b=canvas.getBoundingClientRect();key=GPU.pick(faces,(e.clientX-b.left)*800/b.width,(e.clientY-b.top)*450/b.height)}drag={id:e.pointerId,x:e.clientX,y:e.clientY,yaw,tilt,key,moved:false};surface.setPointerCapture(e.pointerId)});
 surface.addEventListener("pointermove",e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.abs(dx)+Math.abs(dy)>5)drag.moved=true;if(drag.moved){yaw=((drag.yaw+dx*.55+180)%360+360)%360-180;tilt=clamp(drag.tilt+dy*.3,10,75);sync()}});
 surface.addEventListener("pointerup",e=>{if(!drag||drag.id!==e.pointerId)return;const d=drag;drag=null;if(!d.moved&&d.key)onSelect(d.key)});for(const event of ["pointercancel","lostpointercapture"])surface.addEventListener(event,()=>drag=null);}
 $("focus-view").onclick=()=>{const open=$("cockpit-layout").classList.toggle("focus");$("focus-view").setAttribute("aria-pressed",String(open));$("focus-view").textContent=open?"Exit focus":"Focus view"};
 paint();return {select(k){if(keys.includes(k)){selected=k;schedule()}},mode(){return mode}};
}
return {scene,mount};
});
