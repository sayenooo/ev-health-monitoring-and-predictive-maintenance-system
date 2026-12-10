/* Local-only opt-in garage; no network access and no raw CSV persistence. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarGarage=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
  const KEY="healthcar.garage.v1", MAX_VEHICLES=12, MAX_REPORTS=20, MAX_BYTES=3000000;
  const clone=x=>JSON.parse(JSON.stringify(x));
  const text=(v,max)=>typeof v==="string"&&v.length<=max;
  const id=()=>globalThis.crypto?.randomUUID?.()||Date.now().toString(36)+"-"+Math.random().toString(36).slice(2);
  const fields=["battery_v","motor_vibration_rms","inverter_temp_c","coolant_temp_c","charging_kw"];
  function validReport(r){return r&&Number.isInteger(r.rows)&&r.rows>0&&r.rows<=10000&&text(r.source,100)&&r.field_validated===false&&r.trained_model_inference===false&&r.channels&&typeof r.channels==="object"&&Object.keys(r.channels).length>0&&Object.entries(r.channels).every(([k,c])=>fields.includes(k)&&c&&Array.isArray(c.series)&&c.series.length<=401&&Array.isArray(c.recent_breaches)&&c.recent_breaches.length<=20)}
  function create(storage){let state={active:null,vehicles:[]},warning="";
    try{const raw=storage.getItem(KEY);if(raw){const s=JSON.parse(raw);if(!s||!Array.isArray(s.vehicles)||s.vehicles.length>MAX_VEHICLES||!s.vehicles.every(v=>v&&text(v.id,100)&&text(v.name,60)&&v.name.trim()&&text(v.model,60)&&Array.isArray(v.reports)&&v.reports.length<=MAX_REPORTS&&v.reports.every(e=>e&&text(e.id,100)&&Number.isFinite(e.savedAt)&&validReport(e.report)))||new Set(s.vehicles.map(v=>v.id)).size!==s.vehicles.length||(s.active!==null&&!s.vehicles.some(v=>v.id===s.active)))throw Error();state=s}}catch(e){warning="Stored garage is unavailable or invalid. Clear local data to reset."}
    function commit(next){const raw=JSON.stringify(next);if(raw.length>MAX_BYTES)throw Error("Local storage limit reached. Delete older reports.");try{storage.setItem(KEY,raw)}catch(e){throw Error("Browser storage unavailable or full. Report was not saved.")}state=next}
    function edit(fn){const next=clone(state);fn(next);commit(next)}
    function find(s,i){const v=s.vehicles.find(x=>x.id===i);if(!v)throw Error("Vehicle not found.");return v}
    return {warning,list:()=>clone(state.vehicles),active:()=>state.active,history:i=>clone(find(state,i).reports),add(name,model=""){name=String(name).trim();model=String(model).trim();if(!name||name.length>60||model.length>60)throw Error("Enter a vehicle alias (1–60 characters).");if(state.vehicles.length>=MAX_VEHICLES)throw Error("Maximum 12 vehicles.");const i=id();edit(s=>{s.vehicles.push({id:i,name,model,reports:[]});s.active=i});return i},
      select:i=>edit(s=>{find(s,i);s.active=i}),remove:i=>edit(s=>{find(s,i);s.vehicles=s.vehicles.filter(v=>v.id!==i);if(s.active===i)s.active=null}),
      save(i,r){if(i!==state.active)throw Error("Report vehicle does not match active vehicle.");if(!validReport(r))throw Error("Invalid analysis report.");const clean=clone(r);delete clean.csv;delete clean.raw;edit(s=>{const v=find(s,i);if(v.reports.length>=MAX_REPORTS)throw Error("Maximum 20 reports per vehicle. Delete an older report.");v.reports.unshift({id:id(),savedAt:Date.now(),report:clean})})},
      removeReport:(i,r)=>edit(s=>{const v=find(s,i);v.reports=v.reports.filter(e=>e.id!==r)}),
      clear(){try{storage.removeItem(KEY)}catch(e){throw Error("Could not clear browser storage.")}state={active:null,vehicles:[]}}
    };
  }
  return {create};
});
