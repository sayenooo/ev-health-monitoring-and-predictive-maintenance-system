/* Original procedural EV geometry. SVG and WebGL renderers; no OEM dimensions. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./vehicle.js"),require("./cockpit_geometry.js"));else root.HealthCarCockpit3D=factory(root.HealthCarVehicle,root.HealthCarGeometry)})(typeof globalThis!=="undefined"?globalThis:this,function(V,G){
const MODES=["exterior","xray","systems","top","detail"],keys=Object.keys(V.components);
const finite=Number.isFinite,clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const {shell,cabin,details,wheels}=G;
const base=V.mesh(false).filter((f,i)=>i<6||f.key).map(f=>({...f,material:f.key?"system":"chassis"})).concat(wheels);
const normal=(v)=>{const [a,b,c]=v,u=b.map((x,i)=>x-a[i]),w=c.map((x,i)=>x-a[i]);return [u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]};
function shadeNormal(n){const l=Math.hypot(...n)||1;return .52+.48*Math.abs((n[0]*.25-n[1]*.42+n[2]*.87)/l)}
const smooth=new Map();const smoothKey=(f,v)=>f.material+":"+v.map(x=>x.toFixed(6)).join(",");
for(const f of [...shell,...cabin]){const n=normal(f.vertices),l=Math.hypot(...n)||1;for(const v of f.vertices){const k=smoothKey(f,v),a=smooth.get(k)||[0,0,0];smooth.set(k,a.map((x,i)=>x+n[i]/l))}}
function shades(f){const flat=shadeNormal(normal(f.vertices));return f.vertices.map(v=>{const n=smooth.get(smoothKey(f,v));return n?shadeNormal(n):flat})}
function scene({yaw=-30,tilt=32,zoom=1,mode="xray",selected="battery_v"}={}){
 if(![yaw,tilt,zoom].every(finite)||tilt<10||tilt>75||zoom<.65||zoom>1.35||!MODES.includes(mode)||!keys.includes(selected))throw Error("Invalid cockpit camera");
 if(mode==="top")return [];
 const faces=[];
 for(const f of base){
  if(mode==="exterior"&&f.key)continue;
  if(mode==="detail"&&f.key!==selected)continue;
  const lifted=mode==="systems"&&f.key===selected? .9:0;
  faces.push({...f,vertices:f.vertices.map(([x,y,z])=>[x,y,z+lifted]),opacity:f.key?(f.key===selected?1:.48):1});
 }
 if(mode!=="systems"&&mode!=="detail"){for(const f of [...shell,...cabin,...details])faces.push({...f,opacity:mode==="exterior"?1:f.material==="glass"?.12:f.material==="body"?.17:.5})}
 const focused=mode==="detail";let center=[0,0,0],scale=1;if(focused){const vs=faces.flatMap(f=>f.vertices),lo=[0,1,2].map(i=>Math.min(...vs.map(v=>v[i]))),hi=[0,1,2].map(i=>Math.max(...vs.map(v=>v[i])));center=lo.map((v,i)=>(v+hi[i])/2);scale=3.3/Math.max(...hi.map((v,i)=>v-lo[i]));}
 return faces.map(f=>{const p=f.vertices.map(v=>V.project(focused?v.map((x,i)=>(x-center[i])*scale):v,yaw,tilt,zoom));return {...f,points:p.map(([x,y])=>[x,y+(focused?-29:46)]),depths:p.map(v=>v[2]),depth:p.reduce((n,v)=>n+v[2],0)/p.length,shade:shades(f).reduce((a,b)=>a+b,0)/f.vertices.length,vertexShades:shades(f)}}).sort((a,b)=>a.depth-b.depth);
}
function mount(doc,onSelect){
 const $=id=>doc.getElementById(id),svg=$("cockpit3d"),root=$("cockpit-mesh"),canvas=$("cockpit-gpu"),GPU=globalThis.HealthCarCockpitGPU,ns="http://www.w3.org/2000/svg";let selected="battery_v",mode="xray",yaw=-30,tilt=32,zoom=1,drag=null,frame=0,renderer=null,preferred="gpu",faces=[];
 function node(t,a){const n=doc.createElementNS(ns,t);for(const [k,v] of Object.entries(a))n.setAttribute(k,v);return n}
 function fallback(){renderer=null;preferred="svg";$("render-gpu").disabled=true;schedule()}
 try{renderer=GPU.create(canvas,fallback)}catch(e){fallback()}
 function paint(){frame=0;const top=mode==="top";$("stage-mode").textContent={exterior:"EXTERIOR",xray:"X-RAY",systems:"SYSTEMS",top:"TOP VIEW",detail:"COMPONENT"}[mode];$("yaw-readout").textContent=Math.round(yaw)+"°";$("tilt-readout").textContent=Math.round(tilt)+"°";$("zoom-readout").textContent=Math.round(zoom*100)+"%";for(const [id,a,t] of [["angle-front",-30,32],["angle-side",0,10],["angle-high",-30,65]]){const b=$(id);b.disabled=top;b.setAttribute("aria-pressed",String(!top&&yaw===a&&tilt===t&&zoom===1))}$("inspect-component").hidden=mode==="detail";$("back-vehicle").hidden=mode!=="detail";$("detail-mode-label").textContent=mode==="detail"?V.components[selected].name+" · isolated conceptual component":"Vehicle systems · conceptual layout";$("topdown-map").toggleAttribute("hidden",!top);for(const b of $("view-modes").children)b.setAttribute("aria-pressed",String(b.dataset.mode===mode));$("rotation").disabled=$("camera-tilt").disabled=$("camera-zoom").disabled=top;if(top){svg.toggleAttribute("hidden",true);canvas.hidden=true;$("render-status").dataset.renderer="top";$("render-status").textContent="Top view · SVG";return}faces=scene({yaw,tilt,zoom,mode,selected});if(preferred==="gpu"&&renderer){try{canvas.hidden=false;svg.toggleAttribute("hidden",true);const triangles=renderer.render(faces,selected);$("render-status").textContent="WebGL · "+triangles+" triangles";$("render-status").dataset.renderer="webgl";return}catch(e){fallback()}}canvas.hidden=true;svg.toggleAttribute("hidden",false);$("render-status").dataset.renderer="svg";$("render-status").textContent=renderer?"SVG compatibility mode":"SVG fallback · WebGL unavailable";root.replaceChildren();for(const f of faces){const active=f.key===selected;const p=node("polygon",{points:f.points.map(v=>v.map(x=>x.toFixed(1)).join(",")).join(" "),fill:f.key?(active?"#72d2ff":"#577f9c"):f.color,opacity:f.opacity,stroke:active?"#c5edff":f.material==="glass"?"#708da6":"#283d50","stroke-width":active?1.1:.45,style:"filter:brightness("+f.shade.toFixed(3)+")"});if(f.key){p.dataset.key=f.key;p.style.cursor="pointer"}else if(mode!=="exterior"&&["body","glass","trim","light"].includes(f.material))p.style.pointerEvents="none";root.append(p)}}
 function schedule(){if(!frame)frame=requestAnimationFrame(paint)}
 function sync(){ $("rotation").value=yaw;$("camera-tilt").value=tilt;$("camera-zoom").value=Math.round(zoom*100);schedule()}
 $("render-gpu").onclick=()=>{if(renderer){preferred="gpu";schedule()}};$("render-svg").onclick=()=>{preferred="svg";schedule()};
 for(const b of $("view-modes").children)b.onclick=()=>{mode=b.dataset.mode;schedule()};
 $("inspect-component").onclick=()=>{mode="detail";yaw=-30;tilt=32;zoom=1;sync()};$("back-vehicle").onclick=()=>{mode="xray";yaw=-30;tilt=32;zoom=1;sync()};
 for(const id of ["rotation","camera-tilt","camera-zoom"])$(id).oninput=()=>{yaw=Number($("rotation").value);tilt=Number($("camera-tilt").value);zoom=Number($("camera-zoom").value)/100;schedule()};
 for(const [id,a,t] of [["angle-front",-30,32],["angle-side",0,10],["angle-high",-30,65]])$(id).onclick=()=>{if(mode!=="top"){yaw=a;tilt=t;zoom=1;sync()}};
 $("camera-reset").onclick=()=>{yaw=-30;tilt=32;zoom=1;sync()};
 for(const surface of [svg,canvas]){surface.addEventListener("pointerdown",e=>{if(e.button!==0)return;let key=e.target.dataset.key;if(surface===canvas){const b=canvas.getBoundingClientRect();key=GPU.pick(faces,(e.clientX-b.left)*800/b.width,(e.clientY-b.top)*450/b.height)}drag={id:e.pointerId,x:e.clientX,y:e.clientY,yaw,tilt,key,moved:false};surface.setPointerCapture(e.pointerId)});
 surface.addEventListener("pointermove",e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.abs(dx)+Math.abs(dy)>5)drag.moved=true;if(drag.moved){yaw=((drag.yaw+dx*.55+180)%360+360)%360-180;tilt=clamp(drag.tilt+dy*.3,10,75);sync()}});
 surface.addEventListener("pointerup",e=>{if(!drag||drag.id!==e.pointerId)return;const d=drag;drag=null;if(!d.moved&&d.key)onSelect(d.key)});for(const event of ["pointercancel","lostpointercapture"])surface.addEventListener(event,()=>drag=null);}
 $("focus-view").onclick=()=>{const open=$("cockpit-layout").classList.toggle("focus");$("focus-view").setAttribute("aria-pressed",String(open));$("focus-view").textContent=open?"Exit focus":"Focus view"};
 paint();return {select(k){if(keys.includes(k)){selected=k;schedule()}},mode(){return mode}};
}
return {scene,mount};
});
