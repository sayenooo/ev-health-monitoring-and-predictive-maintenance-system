/* Local-only opt-in garage; no network access and no raw CSV persistence. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarGarage=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
  const KEY="healthcar.garage.v1", MAX_VEHICLES=12, MAX_REPORTS=20, MAX_BYTES=3000000;
  const clone=x=>JSON.parse(JSON.stringify(x));
  const text=(v,max)=>typeof v==="string"&&v.length<=max;
  const id=()=>globalThis.crypto?.randomUUID?.()||Date.now().toString(36)+"-"+Math.random().toString(36).slice(2);
  const fields=["battery_v","motor_vibration_rms","inverter_temp_c","coolant_temp_c","charging_kw"];
  function validReport(r){return r&&Number.isInteger(r.rows)&&r.rows>0&&r.rows<=10000&&text(r.source,100)&&r.field_validated===false&&r.trained_model_inference===false&&r.channels&&typeof r.channels==="object"&&Object.keys(r.channels).length>0&&Object.entries(r.channels).every(([k,c])=>fields.includes(k)&&c&&Array.isArray(c.series)&&c.series.length<=401&&Array.isArray(c.recent_breaches)&&c.recent_breaches.length<=20)}
  const taskStates=["open","in_progress","closed"], MAX_TASKS=60;
  const origins=["Illustrative simulated sample — not real EV telemetry","Uploaded CSV — user-provided measurements"];
  const MAX_TASK_EVENTS=30;
  function validTaskEvents(t){
    if(t.events===undefined)return true;
    if(!Array.isArray(t.events)||t.events.length<1||t.events.length>MAX_TASK_EVENTS)return false;
    return t.events.every((e,i)=>e&&typeof e==="object"&&!Array.isArray(e)&&Object.keys(e).length===3&&Number.isFinite(e.at)&&Math.abs(e.at)<=8640000000000000&&taskStates.includes(e.to)&&(e.from===null?i===0&&e.to==="open":taskStates.includes(e.from)&&e.from!==e.to)&&(i===0||e.from===t.events[i-1].to))&&t.events.at(-1).to===t.status;
  }
  function nextTaskEvents(t,status,now){
    if(!taskStates.includes(status)||!taskStates.includes(t.status)||!validTaskEvents(t)||!Number.isFinite(now)||Math.abs(now)>8640000000000000)throw Error("Invalid task history.");
    if(t.status===status)return t.events===undefined?undefined:clone(t.events);
    return [...(t.events||[]),{at:now,from:t.status,to:status}].slice(-MAX_TASK_EVENTS);
  }
  function taskView(tasks,{status="all",channel="all",source="all",order="updated"}={}){
    const rank=t=>taskStates.indexOf(t.status);
    return tasks.filter(t=>(status==="all"||t.status===status)&&(channel==="all"||t.channel===channel)&&(source==="all"||(source==="uploaded"&&t.source===origins[1])||(source==="illustrative"&&t.source===origins[0]))).sort((a,b)=>(order==="open_first"?rank(a)-rank(b):0)||(order==="created"?b.createdAt-a.createdAt:b.updatedAt-a.updatedAt)||a.id.localeCompare(b.id));
  }
  function validTask(t){return t&&text(t.id,100)&&text(t.reportId,100)&&fields.includes(t.channel)&&origins.includes(t.source)&&Number.isInteger(t.breaches)&&t.breaches>0&&t.breaches<=10000&&taskStates.includes(t.status)&&text(t.note,500)&&Number.isFinite(t.createdAt)&&Number.isFinite(t.updatedAt)&&validTaskEvents(t)}
  function create(storage){let state={active:null,vehicles:[]},warning="",lastRaw=null;
    try{const raw=storage.getItem(KEY);lastRaw=raw;if(raw){const s=JSON.parse(raw);if(!s||!Array.isArray(s.vehicles)||s.vehicles.length>MAX_VEHICLES||!s.vehicles.every(v=>v&&text(v.id,100)&&text(v.name,60)&&v.name.trim()&&text(v.model,60)&&Array.isArray(v.reports)&&v.reports.length<=MAX_REPORTS&&v.reports.every(e=>e&&text(e.id,100)&&Number.isFinite(e.savedAt)&&validReport(e.report))&&(v.tasks===undefined||(Array.isArray(v.tasks)&&v.tasks.length<=MAX_TASKS&&v.tasks.every(validTask))))||new Set(s.vehicles.map(v=>v.id)).size!==s.vehicles.length||(s.active!==null&&!s.vehicles.some(v=>v.id===s.active)))throw Error();state=s;for(const v of state.vehicles)v.tasks??=[]}}catch(e){warning="Stored garage is unavailable or invalid. Clear local data to reset."}
    function commit(next){const raw=JSON.stringify(next);if(raw.length>MAX_BYTES)throw Error("Local storage limit reached. Delete older reports.");try{if(storage.getItem(KEY)!==lastRaw)throw Error('Garage changed in another tab. Reload before editing.');storage.setItem(KEY,raw)}catch(e){throw Error(e.message==='Garage changed in another tab. Reload before editing.'?e.message:'Browser storage unavailable or full. Changes not saved.')}lastRaw=raw;state=next}
    function edit(fn){const next=clone(state);fn(next);commit(next)}
    function find(s,i){const v=s.vehicles.find(x=>x.id===i);if(!v)throw Error("Vehicle not found.");return v}
    return {warning,list:()=>clone(state.vehicles),active:()=>state.active,history:i=>clone(find(state,i).reports),add(name,model=""){name=String(name).trim();model=String(model).trim();if(!name||name.length>60||model.length>60)throw Error("Enter a vehicle alias (1–60 characters).");if(state.vehicles.length>=MAX_VEHICLES)throw Error("Maximum 12 vehicles.");const i=id();edit(s=>{s.vehicles.push({id:i,name,model,reports:[],tasks:[]});s.active=i});return i},
      select:i=>edit(s=>{find(s,i);s.active=i}),remove:i=>edit(s=>{find(s,i);s.vehicles=s.vehicles.filter(v=>v.id!==i);if(s.active===i)s.active=null}),
      save(i,r){if(i!==state.active)throw Error("Report vehicle does not match active vehicle.");if(!validReport(r))throw Error("Invalid analysis report.");const clean=clone(r);delete clean.csv;delete clean.raw;edit(s=>{const v=find(s,i);if(v.reports.length>=MAX_REPORTS)throw Error("Maximum 20 reports per vehicle. Delete an older report.");v.reports.unshift({id:id(),savedAt:Date.now(),report:clean})})},
      removeReport:(i,r)=>edit(s=>{const v=find(s,i);v.reports=v.reports.filter(e=>e.id!==r)}),
      tasks:i=>clone(find(state,i).tasks||[]),
      createTask(i,reportId,channel){let newId=id();edit(s=>{const v=find(s,i),entry=v.reports.find(e=>e.id===reportId),c=entry?.report.channels[channel];if(!entry||!fields.includes(channel)||!origins.includes(entry.report.source)||!Number.isInteger(c?.breach_count)||c.breach_count<1||c.breach_count>entry.report.rows)throw Error("A saved report with recorded user-limit breaches is required.");v.tasks??=[];if(v.tasks.some(t=>t.reportId===reportId&&t.channel===channel))throw Error("A task already exists for this report and channel.");if(v.tasks.length>=MAX_TASKS)throw Error("Maximum 60 tasks per vehicle. Delete an older task.");const now=Date.now();v.tasks.unshift({id:newId,reportId,channel,source:entry.report.source,breaches:c.breach_count,status:"open",note:"",createdAt:now,updatedAt:now,events:[{at:now,from:null,to:"open"}]})});return newId},
      updateTask(i,taskId,status,note){if(!taskStates.includes(status)||!text(note,500))throw Error("Invalid task update.");edit(s=>{const t=find(s,i).tasks.find(t=>t.id===taskId);if(!t)throw Error("Task not found.");const now=Date.now(),events=nextTaskEvents(t,status,now);if(events!==undefined)t.events=events;t.status=status;t.note=note;t.updatedAt=now})},
      removeTask:(i,taskId)=>edit(s=>{const v=find(s,i);v.tasks=(v.tasks||[]).filter(t=>t.id!==taskId)}),
      clear(){try{storage.removeItem(KEY)}catch(e){throw Error("Could not clear browser storage.")}lastRaw=null;state={active:null,vehicles:[]}}
    };
  }
  return {create,taskView,validTaskEvents,nextTaskEvents};
});
