"use strict";
const $=id=>document.getElementById(id);
const systems=[
{key:"battery_v",name:"Battery",unit:"V",measurement:"Pack voltage",icon:"M4 7h15v10H4z M19 10h2v4h-2 M7 12h8"},
{key:"motor_vibration_rms",name:"Motor",unit:"m/s²",measurement:"Vibration RMS",icon:"M3 12h3l3-6 5 12 3-6h4"},
{key:"inverter_temp_c",name:"Inverter",unit:"°C",measurement:"Inverter temperature",icon:"M4 4h16v16H4z M7 12h3l2-4 2 8 2-4h1"},
{key:"coolant_temp_c",name:"Thermal",unit:"°C",measurement:"Coolant temperature",icon:"M10 4a2 2 0 0 1 4 0v10a4 4 0 1 1-4 0z M12 9v8"},
{key:"charging_kw",name:"Charging",unit:"kW",measurement:"Charging power",icon:"M13 3L5 14h6l-1 7 9-12h-6z"}
];
const sample="t_s,"+systems.map(x=>x.key).join(",")+"\n"+Array.from({length:9},(_,i)=>[i*10,379-i*.3,0.12+i*.005,43+i,31+i*1.5,0].join(",")).join("\n");
const sampleLimits={battery_v:{min:350,max:410},motor_vibration_rms:{max:.3},inverter_temp_c:{max:65},coolant_temp_c:{max:40},charging_kw:{max:120}};
let active=null,raw=null,source=null,selected=null,sequence=0,controller=null,busy=false;
let reportId=null;
let replay=null,replayTimer=null,replayRequest=null;
const replayLines=sample.split("\n"), replayWindow=120;
const replayBaseDelay=2000;
let replaySpeed=1;
// Deterministic illustrative sensor source, not real EV telemetry or ML inference.
function simulatedRow(index){const i=index-1,phase=i%16,k=phase<=8?phase:16-phase;return [i*10,379-k*.3,.12+k*.005,43+k,31+k*1.5,0].map(v=>Number(v.toFixed(4))).join(",")}
function replayCsv(index){const first=Math.max(1,index-replayWindow+1);return [replayLines[0],...Array.from({length:index-first+1},(_,i)=>simulatedRow(first+i))].join("\n")}
const replayRunning=()=>replay?.state==="playing"||replay?.state==="paused";
const HISTORY_KEY="healthcar.driver.reviews.v1", HISTORY_LIMIT=100;
let historyAvailable=true;
function readHistory(){
 try{const data=JSON.parse(localStorage.getItem(HISTORY_KEY)||"[]");
 if(!Array.isArray(data))throw Error("invalid history");
 return data.filter(x=>x&&typeof x.report==="string"&&x.report.length<=100&&systems.some(s=>s.key===x.key)&&["sample","upload"].includes(x.source)&&Number.isInteger(x.breaches)&&x.breaches>0&&x.breaches<=10000&&typeof x.at==="string"&&Number.isFinite(Date.parse(x.at))).slice(0,HISTORY_LIMIT);
 }catch(e){historyAvailable=false;return []}
}
let reviews=readHistory();
function saveHistory(next){
 try{localStorage.setItem(HISTORY_KEY,JSON.stringify(next));reviews=next;historyAvailable=true;$("history-status").textContent="";return true}
 catch(e){historyAvailable=false;$("history-status").textContent="Browser storage unavailable. Review was not saved.";return false}
}
function newReportId(){return typeof crypto.randomUUID==="function"?crypto.randomUUID():Array.from(crypto.getRandomValues(new Uint32Array(4)),n=>n.toString(16)).join("-")}

function el(tag,text,cls){const node=document.createElement(tag);if(text!==undefined)node.textContent=text;if(cls)node.className=cls;return node}
function state(c){if(!c)return "not_recorded";if(c.breach_count>0)return "review";if(c.latest===null)return "unavailable";return c.state}
const labels={not_recorded:"Not measured",unavailable:"Latest missing",review:"Review readings",within_user_limits:"Within review limits",not_configured:"No limit set"};
const value=(x,u)=>Number.isFinite(x)?Number(x.toFixed(2)).toString()+" "+u:"—";
const systemCards=systems.map(s=>{
 const button=el("button",undefined,"system");
 button.type="button";
 button.dataset.key=s.key;
 button.setAttribute("aria-controls","detail");
 button.addEventListener("click",()=>{
  selected=s.key;
  openView("vehicle");
  render();
  $("detail").scrollIntoView({block:"nearest"});
  $("close-detail").focus({preventScroll:true});
 });
 const icon=el("span",undefined,"sysicon");
 const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
 svg.setAttribute("viewBox","0 0 24 24");
 svg.setAttribute("aria-hidden","true");
 const path=document.createElementNS(svg.namespaceURI,"path");
 path.setAttribute("d",s.icon);
 svg.append(path);
 icon.append(svg);
 const reading=el("span",undefined,"reading"),status=el("span",undefined,"state");
 button.append(icon,el("strong",s.name),reading,status);
 return {button,reading,status};
});
$("systems").append(...systemCards.map(card=>card.button));

function render(){
 const rows=systems.map(s=>({s,c:active?.channels[s.key]}));
 const available=rows.filter(x=>Number.isFinite(x.c?.latest)).length;
 const flagged=rows.filter(x=>x.c?.breach_count>0).length;
 const missing=5-available;
 const configured=rows.filter(x=>x.c&&Number.isFinite(x.c.latest)&&Object.keys(x.c.thresholds).length).length;
 $("source").textContent=source==="sample"?"Illustrative sample · not real EV telemetry":source==="upload"?"Uploaded CSV · user-provided measurements":"No measurements";
 $("available").textContent=active?available+"/5":"—";
 $("review").textContent=active?String(flagged):"—";
 $("headline").textContent=!active?"Ready for a check":flagged?"Review needed":missing?"Measurements incomplete":configured<5?"Measurements received":"No recorded deviations";
 $("summary").textContent=!active?"Load a sample or your own measurement file to get started.":flagged?flagged+" system"+(flagged===1?" has":"s have")+" recorded deviations from the configured review limits.":missing?missing+" system"+(missing===1?" has":"s have")+" no latest measurement. No overall assessment is possible.":configured<5?"Measurements are available, but some or all review limits are not configured.":"Recorded readings stayed within the configured limits. This is not a safety clearance.";
 $("headline").dataset.review=String(flagged>0);
 $("next-action").textContent=flagged?"Review readings →":!active?"Get started →":missing?"Add measurements →":configured<5?"Set review limits →":"Manage data →";
 $("action-title").textContent=!active?"Get your first report":flagged?"Review the highlighted systems":missing?"Complete the missing readings":configured<5?"Set documented review limits":"Keep monitoring";
 $("action-text").textContent=!active?"Try the sample drive or load a non-sensitive measurement file.":flagged?(source==="sample"?"This sample contains a deliberately simulated deviation. Open the highlighted system to see what changed.":"Check the recorded deviation against your vehicle documentation. If you have a vehicle warning or concern, consult qualified service."):missing?"Obtain the missing measurements before drawing conclusions.":configured<5?"Use limits from your vehicle documentation or measurement protocol; do not guess safety thresholds.":"No recorded user-limit deviations in this report. Continue to follow your vehicle's own warnings and maintenance guidance.";
 rows.forEach(({s,c},index)=>{
  const {button,reading,status}=systemCards[index],key=state(c);
  button.setAttribute("aria-expanded",String(selected===s.key));
  reading.textContent=value(c?.latest,s.unit);
  status.dataset.state=key;
  status.textContent=labels[key]||"Unavailable";
 });
 renderDetail();
 renderForecast();
 renderMaintenance();
 $("apply").disabled=!active||busy;
 const file=$("csv").files[0];
 $("csv").disabled=busy;
 $("analyze").disabled=busy||!file||file.size===0||file.size>1_000_000;
 $("file-feedback").textContent=!file?"Choose a CSV with recorded measurements.":file.size===0?"This file is empty. Choose another CSV.":file.size>1_000_000?"This file exceeds 1 MB. Choose a smaller CSV.":busy?"Processing your selected file…":"File selected · "+Math.max(1,Math.ceil(file.size/1024))+" KB · ready to analyze."+(replayRunning()?" Analyzing will end the simulation.":"");
 $("data-result").hidden=!active||busy;
 $("data-demo").hidden=!!active&&!replayRunning();
 $("analyze").className=active?"secondary":"primary";
 $("demo").disabled=busy||replayRunning();
 $("replay-start").disabled=busy||replayRunning();
 $("replay-start").hidden=replayRunning();
 $("demo").hidden=replayRunning();
 $("data-demo").disabled=busy;
 $("apply").disabled=$("apply").disabled||replayRunning();
 renderReplay();
 $("report-context-source").textContent=$("source").textContent;
}
function reviewExplanation(c,s){
 const v=c.recent_breaches.at(-1)?.value;
 if(!Number.isFinite(v))return "A recorded reading crossed a configured review limit.";
 const r=c.thresholds;
 const relation=Number.isFinite(r.max)&&v>r.max?"above the configured maximum of "+value(r.max,s.unit):Number.isFinite(r.min)&&v<r.min?"below the configured minimum of "+value(r.min,s.unit):"outside the configured limits";
 return "Most recent deviation: "+value(v,s.unit)+" — "+relation+". "+(source==="sample"?"This is a limit configured for the illustrative sample, not a manufacturer or safety threshold.":"This is a user-defined review limit, not a certified safety threshold.");
}
function renderDetail(){
 const s=systems.find(x=>x.key===selected);
 $("detail").hidden=!s;if(!s)return;
 const c=active?.channels[s.key];$("detail-name").textContent=s.name+" · "+s.measurement;
 const root=$("detail-content");root.replaceChildren(el("p",labels[state(c)]||"Unavailable","muted"));
 if(!c){root.append(el("p","No readings for this system in the current report."));const link=el("a","Add measurements →","secondary");link.href="#input";root.append(link);return}
 const metrics=el("div",undefined,"detail-grid");
 for(const [k,v] of [["Latest",value(c.latest,s.unit)],["Recorded deviations",String(c.breach_count)],["Available samples",c.available+"/"+active.rows],["Minimum",value(c.min,s.unit)],["Maximum",value(c.max,s.unit)],["Review limits",Object.keys(c.thresholds).length?[c.thresholds.min!==undefined?"Min "+c.thresholds.min:null,c.thresholds.max!==undefined?"Max "+c.thresholds.max:null].filter(Boolean).join(" / "):"Not configured"]]){let m=el("div",undefined,"metric");m.append(el("span",k),el("b",v));metrics.append(m)}
 root.append(metrics);
 if(!Object.keys(c.thresholds).length){const note=el("p","Review limits are not configured. Use documented limits for your measurements.","muted");const link=el("a","Configure review limits →","secondary");link.href="#input";link.addEventListener("click",()=>{$("limits").closest("details").open=true});root.append(note,link)}
 if(c.latest===null)root.append(el("p","Latest value is missing. Earlier readings do not establish current state."));
 if(c.breach_count>0){root.append(el("p",reviewExplanation(c,s)+" This is a review flag, not a confirmed fault."))}
 if(c.trend&&Number.isFinite(c.trend.estimate)){const link=el("button","View measurement trend →","secondary");link.type="button";link.addEventListener("click",()=>{$("forecast-system").value=s.key;renderForecast();openView("predictions");$("forecast-system").focus({preventScroll:true})});root.append(link)}
}
function renderForecast(){
 const s=systems.find(x=>x.key===$("forecast-system").value);
 const root=$("forecast-output");root.replaceChildren();
 drawMeasurementHistory(s,active?.channels[s.key]);
 $("forecast-source").textContent=source==="sample"?"Illustrative sample · not real EV telemetry":source==="upload"?"Uploaded CSV · current report":"No measurements loaded";
 const c=active?.channels[s.key],t=c?.trend;
 const usable=Number.isFinite(c?.latest)&&t?.method==="Unvalidated local linear trend"&&t.horizon_s===120&&t.confidence_interval===null&&Number.isFinite(t.estimate)&&Number.isFinite(t.slope_per_min)&&t.persistence===c.latest;
 if(!usable){root.append(el("p",active?"Trend unavailable. A recent contiguous, regularly sampled history and latest reading are required.":"Load a sample drive or CSV to see available projections.","forecast-empty"));if(!active){const link=el("a","Choose measurement data →","secondary");link.href="#input";root.append(link)}return}
 const direction=t.slope_per_min>0?"Rising":t.slope_per_min<0?"Falling":"Flat";
 const stats=el("div",undefined,"forecast-stats");
 for(const [label,v] of [["Last recorded",value(c.latest,s.unit)],["Recent fitted direction",direction],["Available readings",String(c.available)]]){
  const m=el("div",undefined,"metric");m.append(el("span",label),el("b",v));stats.append(m)
 }
 root.append(stats,el("p","No validated numerical forecast for this report.","forecast-direction"),el("p","Direction describes an unvalidated fit to recent measurements (at most 12 points). It does not predict a future temperature, fault or safety condition.","muted"));
 if(source==="sample")root.append(el("p","Illustrative sample only; this is not a trained ML model.","muted"));
}
$("forecast-system").addEventListener("change",renderForecast);
const driverViews=new Set(["overview","vehicle","predictions","driver-maintenance","input"]);
let currentView="overview";
function syncDriverNavigation(){
 const requested=location.hash.slice(1);
 currentView=driverViews.has(requested)?requested:"overview";
 document.body.dataset.driverView=currentView;
 for(const link of document.querySelectorAll(".top nav a")){
  if(link.getAttribute("href")==="#"+currentView)link.setAttribute("aria-current","location");else link.removeAttribute("aria-current");
 }
 for(const section of document.querySelectorAll("[data-driver-screen]")){
  const visible=section.dataset.driverScreen.split(" ").includes(currentView);
  section.classList.toggle("driver-screen-hidden",!visible);
 }
 $("report-context").hidden=currentView==="overview"||currentView==="vehicle";
 $("report-context-source").textContent=$("source").textContent;
 window.scrollTo(0,0);
}
function openView(view){
 if(!driverViews.has(view))return;
 if(location.hash!=="#"+view)location.hash=view;
 syncDriverNavigation();
}
window.addEventListener("hashchange",()=>{const requested=location.hash.slice(1);if((driverViews.has(requested)?requested:"overview")!==currentView)syncDriverNavigation()});syncDriverNavigation();
function renderMaintenance(){
 const queue=$("maintenance-queue"),history=$("maintenance-history");
 queue.replaceChildren();history.replaceChildren();
 $("maintenance-source").textContent=source==="sample"?"Illustrative sample · not real EV telemetry":source==="upload"?"Uploaded CSV · current report":"No current report";
 const flagged=systems.filter(s=>active?.channels[s.key]?.breach_count>0);
 if(!flagged.length){queue.append(el("p",active?"No recorded deviations to review in this report. Missing data or unset limits are not an all-clear.":"Load a report to see its review items.","forecast-empty"));if(!active){const link=el("a","Choose measurement data →","secondary");link.href="#input";queue.append(link)}}
 for(const s of flagged){
  const c=active.channels[s.key],done=reviews.some(x=>x.report===reportId&&x.key===s.key);
  const item=el("article",undefined,"review-item");const info=el("div");
  info.append(el("strong",s.name+" · Review readings"),el("p",c.breach_count+" recorded deviation"+(c.breach_count===1?"":"s")+" from configured limits.","muted"),el("p",c.latest===null?"Latest reading missing. Obtain the measurement and review earlier deviations.":source==="sample"?"Review the sample readings; the configured limit is illustrative.":"Check the reading, units and documented limits; consult qualified service for vehicle warnings or concerns.","review-guidance"));
  info.append(el("p",reviewExplanation(c,s),"muted"));
  const actions=el("div",undefined,"review-actions"),inspect=el("button","View readings","secondary"),mark=el("button",done?"Reviewed":"Mark reviewed","primary");
  if(done)info.append(el("p","Review recorded in this browser. The original deviation remains in the report.","muted"));
  inspect.type="button";mark.type="button";mark.disabled=done||!reportId||busy||replayRunning();
  inspect.addEventListener("click",()=>document.querySelector('[data-key="'+s.key+'"]')?.click());
  mark.addEventListener("click",()=>{if(!active||!reportId||busy||replayRunning()||reviews.some(x=>x.report===reportId&&x.key===s.key))return;
   const entry={report:reportId,key:s.key,source,breaches:c.breach_count,at:new Date().toISOString()};
   if(saveHistory([entry,...reviews].slice(0,HISTORY_LIMIT)))renderMaintenance();
  });
  actions.append(inspect,mark);item.append(info,actions);queue.append(item);
 }
 if(!reviews.length)history.append(el("p","No recorded review actions yet.","forecast-empty"));
 for(const entry of reviews){
  const s=systems.find(s=>s.key===entry.key),row=el("div",undefined,"review-history-row");
  row.append(el("strong",s.name),el("span",entry.source==="sample"?"Illustrative sample":"Uploaded measurements","muted"),el("span",entry.breaches+" deviations · Reviewed"),el("time",new Intl.DateTimeFormat("en-GB",{day:"2-digit",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",hourCycle:"h23",timeZone:"Asia/Seoul"}).format(new Date(entry.at))+" KST","muted"));history.append(row);
 }
 $("clear-history").disabled=!reviews.length;
 if(!historyAvailable&&(!$("history-status").textContent))$("history-status").textContent="Saved review history could not be loaded.";
}
$("clear-history").addEventListener("click",()=>{if(!reviews.length)return;if(!window.confirm("Clear the review history stored in this browser?"))return;try{localStorage.removeItem(HISTORY_KEY);reviews=[];historyAvailable=true;$("history-status").textContent="Review history cleared.";renderMaintenance()}catch(e){$("history-status").textContent="Could not clear browser history."}});
function fields(){
 const root=$("limit-fields");root.replaceChildren();
 for(const s of systems){const c=active?.channels[s.key];if(!c)continue;const row=el("div",undefined,"limit-row");row.append(el("strong",s.name+" ("+s.unit+")"));
 for(const type of ["min","max"]){const label=el("label",type==="min"?"Minimum":"Maximum");const input=el("input");input.type="number";input.step="any";input.name=s.key+"_"+type;input.value=c.thresholds[type]??"";label.append(input);row.append(label)}root.append(row)}
}
function validResult(d){
 if(!d||d.field_validated!==false||d.trained_model_inference!==false||!Number.isInteger(d.rows)||d.rows<1||!d.channels||typeof d.channels!=="object"||!Object.keys(d.channels).length)throw Error("Unexpected analysis response.");
 for(const [key,c] of Object.entries(d.channels)){
 if(!systems.some(s=>s.key===key)||!c||![ "unavailable","not_configured","review","within_user_limits"].includes(c.state)||!(c.latest===null||Number.isFinite(c.latest))||!Number.isInteger(c.available)||!Number.isInteger(c.missing)||c.available<0||c.missing<0||c.available+c.missing!==d.rows||!Number.isInteger(c.breach_count)||c.breach_count<0||c.breach_count>c.available||!c.thresholds||!Array.isArray(c.recent_breaches))throw Error("Unexpected measurement result.");
 }return d
}
async function run(csv,limits,kind){
 clearReplay();
 const id=++sequence;controller?.abort();controller=new AbortController();busy=true;active=null;source=null;raw=null;selected=null;reportId=null;fields();$("error").hidden=true;$("progress").textContent="Analyzing measurements…";render();
 try{const res=await fetch("/api/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({csv,thresholds:limits}),signal:controller.signal});
 if(!res.ok)throw Error("Could not analyze the file. Check the supported CSV headers, numeric values and limits.");
 const data=validResult(await res.json());if(id!==sequence)return;active=data;source=kind;raw=csv;reportId=newReportId();fields();$("progress").textContent=data.rows+" measurement rows analyzed.";
 }catch(e){if(id!==sequence)return;$("error").textContent=e.name==="AbortError"?"Analysis canceled.":e.message;$("error").hidden=false;$("progress").textContent=""}
 finally{if(id===sequence){busy=false;render()}}
}
function loadSample(){ $("csv").value="";openView("overview");run(sample,sampleLimits,"sample") }
$("demo").addEventListener("click",loadSample);
$("data-demo").addEventListener("click",loadSample);
$("download-sample").addEventListener("click",()=>{const url=URL.createObjectURL(new Blob([sample+"\n"],{type:"text/csv;charset=utf-8"}));const link=el("a");link.href=url;link.download="healthcar-illustrative-example.csv";document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000)});
$("csv").addEventListener("change",()=>{if(!busy)$("error").hidden=true;render()});
$("analyze").addEventListener("click",async()=>{const f=$("csv").files[0];if(!f||busy)return;if(f.size>1_000_000){$("error").textContent="Choose a CSV smaller than 1 MB."; $("error").hidden=false;return}const id=++sequence;busy=true;render();try{const csv=await f.text();if(id===sequence)await run(csv,{},"upload")}catch(e){if(id===sequence){$("error").textContent="Could not read the selected file.";$("error").hidden=false}}finally{if(id===sequence){busy=false;render()}}});
$("limits").addEventListener("submit",e=>{e.preventDefault();if(!active||!raw||busy)return;const rules={};for(const s of systems){if(!active.channels[s.key])continue;let rule={};for(const type of ["min","max"]){const x=e.target.elements.namedItem(s.key+"_"+type);if(x&&x.value!=="")rule[type]=Number(x.value)}if(Object.keys(rule).length)rules[s.key]=rule}run(raw,rules,source)});
$("next-action").addEventListener("click",()=>{
 const flagged=systems.findIndex(s=>active?.channels[s.key]?.breach_count>0);
 if(flagged>=0){
  systemCards[flagged].button.click();
  return;
 }
 openView("input");
 const channels=systems.map(s=>active?.channels[s.key]);
 const unset=channels.findIndex(c=>c&&Object.keys(c.thresholds).length===0);
 if(unset>=0&&channels.every(c=>Number.isFinite(c?.latest))){
  $("limits").closest("details").open=true;
  $("limits").elements.namedItem(systems[unset].key+"_min")?.focus();
 }else{
  $("csv").focus({preventScroll:true});
 }
});
$("close-detail").addEventListener("click",()=>{const key=selected;selected=null;openView("vehicle");render();document.querySelector('[data-key="'+key+'"]')?.focus()});
$("reset").addEventListener("click",()=>{clearReplay();sequence++;controller?.abort();busy=false;active=null;source=null;raw=null;selected=null;reportId=null;$("csv").value="";$("error").hidden=true;$("progress").textContent="";fields();render()});

function drawMeasurementHistory(s,c){
 const root=$("measurement-history");root.replaceChildren();
 if(!Array.isArray(c?.series))return;
 const series=c.series.filter(p=>Array.isArray(p)&&Number.isFinite(p[0])&&(p[1]===null||Number.isFinite(p[1]))).slice(-120),observed=series.filter(p=>p[1]!==null);
 if(!observed.length)return;
 root.append(el("h3","Recorded measurements"),el("p","Observed points only · "+s.unit+" · elapsed measurement time. No future values.","muted"));
 const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 520 190");svg.setAttribute("role","img");svg.setAttribute("aria-label",s.name+" recorded measurement history, "+observed.length+" available points");svg.setAttribute("class","forecast-chart");
 const tag=(n,a,t)=>{const e=document.createElementNS(ns,n);for(const [k,v] of Object.entries(a))e.setAttribute(k,String(v));if(t!==undefined)e.textContent=t;svg.append(e);return e};
 const lo=Math.min(...observed.map(p=>p[1])),hi=Math.max(...observed.map(p=>p[1])),span=Math.max(hi-lo,Math.abs(hi)*.02,.001),bottom=lo-(span-(hi-lo))/2,t0=series[0][0],t1=series.at(-1)[0],x=t=>90+390*(t-t0)/Math.max(1,t1-t0),y=v=>140-105*(v-bottom)/span;
 for(const fraction of [0,.5,1]){const v=bottom+span*fraction,yy=y(v);tag("line",{x1:90,x2:480,y1:yy,y2:yy,stroke:"#e5e9e3"});tag("text",{x:80,y:yy+4,"text-anchor":"end","font-size":11,fill:"#5c6660"},value(v,s.unit))}
 let path="",connected=false;for(const [t,v] of series){if(v===null){connected=false;continue}path+=(connected?"L":"M")+x(t)+" "+y(v)+" ";connected=true}
 tag("path",{d:path,fill:"none",stroke:"#386b48","stroke-width":2.5});for(const [t,v] of observed)tag("circle",{cx:x(t),cy:y(v),r:2.5,fill:"#386b48"});
 tag("text",{x:90,y:174,"font-size":11,fill:"#5c6660"},t0+" s");if(t1!==t0)tag("text",{x:480,y:174,"text-anchor":"end","font-size":11,fill:"#5c6660"},t1+" s");
 root.append(svg);
}
function renderReplay(){
 $("replay-bar").hidden=!replay;
 if(!replay)return;
 const labels={playing:"Live simulation · receiving",paused:"Simulation · paused",stopped:"Simulation · stopped",error:"Simulation · interrupted"};
 const status=$("replay-status");
 if(status.textContent!==labels[replay.state])status.textContent=labels[replay.state];
 const delaySeconds=replayBaseDelay/replaySpeed/1000;
 $("replay-count").textContent=replay.index+(replay.index===1?" reading":" readings")+" received · latest "+(replay.index?new Date(replay.receivedAt).toLocaleTimeString("en-GB",{timeZone:"Asia/Seoul",hour12:false})+" KST":"awaiting data")+" · "+delaySeconds+" s between analyses · simulated data, not real EV telemetry";
 $("replay-pause").textContent=replay.state==="paused"?"Resume":"Pause";
 $("replay-pause").disabled=!replayRunning();
 $("replay-restart").disabled=busy;
 $("replay-stop").disabled=!replayRunning();
}
function cancelReplayStep(){
 clearTimeout(replayTimer);
 replayTimer=null;
 replayRequest?.abort();
 replayRequest=null;
}
window.addEventListener("pagehide",cancelReplayStep);
window.addEventListener("pageshow",event=>{
 if(event.persisted&&replay?.state==="playing")replayStep(replay);
});
function clearReplay(){cancelReplayStep();replay=null;renderReplay()}
function queueReplayStep(session){
 clearTimeout(replayTimer);
 replayTimer=setTimeout(()=>{
  replayTimer=null;
  replayStep(session);
 },replayBaseDelay/replaySpeed);
}
function finishReplay(state){
 cancelReplayStep();
 if(!replay)return;replay.state=state;
 if(active&&replay.index){reportId=newReportId();raw=replayCsv(replay.index);fields()}
 render();
}
async function replayStep(session){
 if(replay!==session||session.state!=="playing"||replayRequest)return;
 const index=session.index+1,ctrl=new AbortController();replayRequest=ctrl;
 const deadline=setTimeout(()=>ctrl.abort("timeout"),8000);
 try{
  const res=await fetch("/api/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({csv:replayCsv(index),thresholds:sampleLimits}),signal:ctrl.signal});
  if(!res.ok)throw Error("Sample replay analysis failed.");
  const next=validResult(await res.json());
  if(replay!==session||session.state!=="playing"||ctrl.signal.aborted)return;
  if(next.rows!==Math.min(index,replayWindow))throw Error("Unexpected sample replay response.");
  active=next;source="sample";session.index=index;session.receivedAt=Date.now();render();
  queueReplayStep(session);
 }catch(e){if(replay===session&&session.state==="playing"&&(!ctrl.signal.aborted||ctrl.signal.reason==="timeout")){$("error").textContent="Simulation interrupted. Displayed readings are the last successfully analyzed sample, not current telemetry."; $("error").hidden=false;finishReplay("error")}}
 finally{clearTimeout(deadline);if(replayRequest===ctrl)replayRequest=null}
}
function startSimulation(){
 if(busy)return;
 clearReplay();sequence++;controller?.abort();active=null;source=null;raw=null;selected=null;reportId=null;fields();$("error").hidden=true;$("progress").textContent="";$("csv").value="";
 replay={state:"playing",index:0,receivedAt:null};render();replayStep(replay);
}
$("replay-start").addEventListener("click",startSimulation);
$("replay-restart").addEventListener("click",startSimulation);
$("replay-speed").addEventListener("change",event=>{
 replaySpeed=Number(event.target.value);
 if(replay?.state==="playing"&&replayTimer!==null)queueReplayStep(replay);
 renderReplay();
});
$("replay-pause").addEventListener("click",()=>{
 if(!replayRunning())return;
 if(replay.state==="playing"){replay.state="paused";cancelReplayStep();render()}
 else{replay.state="playing";render();replayStep(replay)}
});
$("replay-stop").addEventListener("click",()=>{if(replayRunning())finishReplay("stopped")});
render();
if(new URLSearchParams(location.search).get("autoplay")!=="0"&&currentView!=="input")startSimulation();
