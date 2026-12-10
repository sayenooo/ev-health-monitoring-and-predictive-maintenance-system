/* Orthographic 3D geometry and report adapter. No external dependencies. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarVehicle=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
const components={
 battery_v:{name:"Battery",measurement:"Pack voltage",unit:"V",color:"#6ec8ff"},
 motor_vibration_rms:{name:"Motor",measurement:"Vibration RMS",unit:"m/s²",color:"#ad9cff"},
 inverter_temp_c:{name:"Inverter",measurement:"Inverter temperature",unit:"°C",color:"#ffcc77"},
 coolant_temp_c:{name:"Thermal",measurement:"Coolant temperature",unit:"°C",color:"#70ddc2"},
 charging_kw:{name:"Charging",measurement:"Charging power",unit:"kW",color:"#ee9ccf"}
};
const validStates=["review","within_user_limits","not_configured","unavailable"];
const origins=["Illustrative simulated sample — not real EV telemetry","Uploaded CSV — user-provided measurements"];
const finite=x=>typeof x==="number"&&Number.isFinite(x);
function reading(report,key){
 if(!components[key])throw Error("Unknown component");
 const empty={status:"unavailable",value:null,breaches:null,available:null,missing:null,series:[],source:null,trend:null};
 if(!report||!origins.includes(report.source)||report.field_validated!==false||report.trained_model_inference!==false)return empty;
 const c=report.channels?.[key];if(!c||!validStates.includes(c.state)||!Number.isInteger(report.rows)||report.rows<1||!Number.isInteger(c.available)||!Number.isInteger(c.missing)||c.available<0||c.missing<0||c.available+c.missing!==report.rows||!Number.isInteger(c.breach_count)||c.breach_count<0||c.breach_count>c.available)return {...empty,source:report.source};
 const series=Array.isArray(c.series)?c.series.filter(p=>Array.isArray(p)&&p.length===2&&finite(p[0])&&(p[1]===null||finite(p[1]))).slice(0,401):[];
 const value=finite(c.latest)?c.latest:null;
 const state=value===null||c.state==="unavailable"?"unavailable":c.state;
 return {status:state,value:state==="unavailable"?null:value,breaches:c.breach_count,available:c.available,missing:c.missing,series,source:report.source,
 trend:c.trend&&finite(c.trend.estimate)&&c.trend.horizon_s===120?c.trend.estimate:null};
}
function box(x,y,z,sx,sy,sz,key,color){
 const v=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([a,b,c])=>[x+a*sx/2,y+b*sy/2,z+c*sz/2]);
 return [[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]].map((ids,i)=>({vertices:ids.map(j=>v[j]),key,color,shade:[.55,1,.7,.83,.73,.63][i]}))
}
function wheel(x,y,z){
 const N=20,v=[];for(const side of [-1,1])for(let i=0;i<N;i++){const a=i*2*Math.PI/N;v.push([x+Math.cos(a)*.52,y+side*.22,z+Math.sin(a)*.52])}
 const faces=[];for(let i=0;i<N;i++){let j=(i+1)%N;faces.push({vertices:[v[i],v[j],v[j+N],v[i+N]],key:null,color:"#253449",shade:.9})}
 for(let s=0;s<2;s++){faces.push({vertices:v.slice(s*N,(s+1)*N),key:null,color:"#43556e",shade:1});const rim=v.slice(s*N,(s+1)*N).map(([a,b,c])=>[x+(a-x)*.56,b+(s?1:-1)*.006,z+(c-z)*.56]);faces.push({vertices:rim,key:null,color:"#a5b8d0",shade:1})}
 return faces;
}
function mesh(shell=true){
 const out=[...box(0,0,.32,6.9,2.55,.24,null,"#31435b")];
 for(const x of [-2.42,2.42])for(const y of [-1.42,1.42])out.push(...wheel(x,y,.53));
 const add=(k,x,y,z,a,b,c)=>out.push(...box(x,y,z,a,b,c,k,components[k].color));
 add("battery_v",-.15,0,.58,3.75,1.9,.32);
 // Separate pack modules (select same component).
 for(let i=0;i<8;i++)add("battery_v",-1.7+i*.44,0,.81,.36,1.72,.10);
 add("motor_vibration_rms",2.38,0,.77,1.12,1.25,.66);
 add("inverter_temp_c",1.53,-.65,1.10,.65,.66,.39);
 add("coolant_temp_c",2.98,0,.83,.31,1.75,.84);
 add("charging_kw",-2.8,.66,.88,.68,.67,.55);
 if(shell){
  // Outline-only body profile; deliberately generic, no OEM geometry.
  const profile=[[-3.42,.4],[-3.42,1.06],[-2.55,1.32],[-1.25,2.05],[.95,2.05],[2.15,1.26],[3.42,1.06],[3.42,.4]];
  for(const y of [-1.32,1.32])out.push({vertices:profile.map(([x,z])=>[x,y,z]),key:null,color:"#7395b7",wire:true,shade:1});
  for(let i=0;i<profile.length;i++){const [x,z]=profile[i];out.push({vertices:[[x,-1.32,z],[x,1.32,z]],key:null,color:"#7395b7",wire:true,shade:1})}
 }
 return out;
}
function project(p,yaw,tilt,zoom){
 const a=yaw*Math.PI/180,b=tilt*Math.PI/180, [x,y,z]=p;
 const u=x*Math.cos(a)-y*Math.sin(a),v=x*Math.sin(a)+y*Math.cos(a);
 return [400+u*78*zoom,254+(v*Math.sin(b)-z*Math.cos(b))*78*zoom,v*Math.cos(b)+z*Math.sin(b)];
}
function scene(yaw=35,tilt=28,zoom=1,shell=true){
 if(![yaw,tilt,zoom].every(finite)||tilt<10||tilt>75||zoom<.6||zoom>1.6)throw Error("Invalid camera");
 return mesh(shell).map(f=>{const p=f.vertices.map(v=>project(v,yaw,tilt,zoom));return {...f,points:p.map(v=>v.slice(0,2)),depth:p.reduce((a,v)=>a+v[2],0)/p.length}}).sort((a,b)=>a.depth-b.depth)
}
return {components,reading,mesh,project,scene};
});
