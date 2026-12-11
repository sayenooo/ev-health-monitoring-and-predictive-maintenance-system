/* Shared shell: read-only summary of one selected local vehicle. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else{root.HealthCarWorkspace=api;api.mount(root)}})(typeof globalThis!=="undefined"?globalThis:this,function(){
const KEYS={battery_v:["Battery","V"],motor_vibration_rms:["Motor","m/s²"],inverter_temp_c:["Inverter","°C"],coolant_temp_c:["Thermal","°C"],charging_kw:["Charging","kW"]};
const SOURCES=["Illustrative simulated sample — not real EV telemetry","Uploaded CSV — user-provided measurements"];
const finite=x=>typeof x==="number"&&Number.isFinite(x);
function summarize(vehicles,id){
 const v=vehicles.find(x=>x.id===id);
 const blank=()=>Object.fromEntries(Object.keys(KEYS).map(k=>[k,{value:null,state:"unavailable"}]));
 if(!v)return {name:null,source:null,reports:0,breaches:null,openTasks:null,channels:null,components:blank(),savedAt:null};
 const e=v.reports?.[0],r=e?.report,valid=r&&SOURCES.includes(r.source)&&r.field_validated===false&&r.trained_model_inference===false;
 const result={name:v.name,source:valid?r.source:null,reports:v.reports?.length||0,breaches:null,openTasks:(v.tasks||[]).filter(t=>t.status==="open"||t.status==="in_progress").length,channels:null,components:blank(),savedAt:valid?e.savedAt:null};
 if(!valid)return result;
 let count=0,breaches=0,complete=true;
 for(const k of Object.keys(KEYS)){const c=r.channels?.[k];if(!c)continue;if(!Number.isInteger(c.breach_count)||c.breach_count<0||c.breach_count>r.rows){complete=false;continue}breaches+=c.breach_count;const state=["review","within_user_limits","not_configured"].includes(c.state)&&finite(c.latest)?c.state:"unavailable";result.components[k]={value:state==="unavailable"?null:c.latest,state};if(state!=="unavailable")count++}
 result.breaches=complete?breaches:null;result.channels=count;return result
}
function mount(w){const d=w.document,$=id=>d.getElementById(id);if(!$("hc-active-context"))return;const toggle=$("hc-nav-toggle"),nav=$("hc-navigation");if(toggle&&nav){toggle.onclick=()=>{const open=toggle.getAttribute("aria-expanded")!=="true";toggle.setAttribute("aria-expanded",String(open));nav.classList.toggle("hc-nav-open",open)};nav.addEventListener("click",e=>{if(e.target.closest("a")){toggle.setAttribute("aria-expanded","false");nav.classList.remove("hc-nav-open")}})}const fmt=x=>x==null?"—":Number(x).toLocaleString(undefined,{maximumFractionDigits:2});
 function draw(){let s;try{const g=w.HealthCarGarage.create(w.localStorage);s=summarize(g.list(),g.active());$("hc-active-context").textContent=g.warning?"Local garage unavailable":"Local garage: "+(s.name||"no selected vehicle")}catch(e){s=summarize([],null);$("hc-active-context").textContent="Local garage unavailable"}
 if(!$("hc-vehicle-name"))return;$("hc-vehicle-name").textContent=s.name||"Your vehicle overview";$("hc-report-context").textContent=s.source?s.source+" · saved "+new Date(s.savedAt).toLocaleString():s.name?"No saved report for this vehicle.":"Add a vehicle, import telemetry and save a report.";
 for(const [k,v] of Object.entries({"hc-reports":s.name?s.reports:null,"hc-breaches":s.breaches,"hc-tasks":s.openTasks,"hc-channels":s.channels}))$(k).textContent=fmt(v);
 const root=$("hc-components");root.replaceChildren();for(const [k,[name,unit]] of Object.entries(KEYS)){const c=s.components[k],table=root.tagName==="TBODY",a=d.createElement(table?"tr":"article"),l=d.createElement(table?"td":"span"),v=d.createElement(table?"td":"strong"),status=d.createElement(table?"td":"span");l.textContent=name;v.textContent=c.value===null?"—":fmt(c.value)+" "+unit;status.textContent={review:"User limit exceeded",within_user_limits:"Within user limits",not_configured:"No limits set",unavailable:"Unavailable"}[c.state];status.className=c.state==="review"?"hc-review":c.state==="within_user_limits"?"hc-within":"";a.append(l,v,status);root.append(a)}}
 w.addEventListener("hc-garage-changed",draw);w.addEventListener("storage",e=>{if(e.key==="healthcar.garage.v1"||e.key===null)draw()});draw()
}return {summarize,mount}
});
