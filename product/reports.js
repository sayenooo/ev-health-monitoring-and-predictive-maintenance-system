/* Local-only deterministic report builder. No network or generated diagnosis. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarReports=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
const CHANNELS={battery_v:["Battery voltage","V"],motor_vibration_rms:["Motor vibration","m/s²"],inverter_temp_c:["Inverter temperature","°C"],coolant_temp_c:["Coolant temperature","°C"],charging_kw:["Charging power","kW"]};
const SOURCES=["Illustrative simulated sample — not real EV telemetry","Uploaded CSV — user-provided measurements"];
const finite=v=>typeof v==="number"&&Number.isFinite(v),count=(v,n)=>Number.isInteger(v)&&v>=0&&v<=n;
const safeDate=t=>finite(t)&&Math.abs(t)<=8640000000000000;
function build(vehicles,vehicleId,reportId){
 const v=vehicles.find(x=>x.id===vehicleId),e=v?.reports.find(x=>x.id===reportId),r=e?.report;
 if(!r||!SOURCES.includes(r.source)||r.field_validated!==false||r.trained_model_inference!==false||!Number.isInteger(r.rows)||r.rows<1||r.rows>10000||!finite(r.duration_s)||r.duration_s<0||!safeDate(e.savedAt))throw Error("Select a valid saved report.");
 const channels=[];
 for(const [key,[name,unit]] of Object.entries(CHANNELS)){
  const c=r.channels?.[key],base={key,name,unit,state:"not_recorded",available:null,missing:null,latest:null,min:null,max:null,mean:null,thresholds:null,breaches:null,trend:null};
  if(!c){channels.push(base);continue}
  if(c.unit!==unit||!count(c.available,r.rows)||!count(c.missing,r.rows)||c.available+c.missing!==r.rows||!count(c.breach_count,c.available)||!(c.latest===null||finite(c.latest))||!["review","within_user_limits","not_configured","unavailable"].includes(c.state))throw Error("Saved measurement summary is invalid.");
  const th=c.thresholds;if(!th||typeof th!=="object"||Array.isArray(th)||Object.keys(th).some(k=>!["min","max"].includes(k)||!finite(th[k]))||("min" in th&&"max" in th&&th.min>=th.max))throw Error("Saved limits are invalid.");
  if(c.available===0?(c.min!==null||c.max!==null||c.mean!==null||c.latest!==null):(![c.min,c.max,c.mean].every(finite)||c.min>c.max||c.mean<c.min-1e-6||c.mean>c.max+1e-6||(c.latest!==null&&(c.latest<c.min||c.latest>c.max))))throw Error("Saved statistics are invalid.");
  const state=c.latest===null?"unavailable":!Object.keys(th).length?"not_configured":(("min" in th&&c.latest<th.min)||("max" in th&&c.latest>th.max))?"review":"within_user_limits";
  if(state!==c.state||(state==="review"&&c.breach_count===0)||(!Object.keys(th).length&&c.breach_count!==0))throw Error("Saved review state is inconsistent.");
  const t=c.trend;let trend=null;
  if(t!==null&&t!==undefined){
    if(t.method!=="Unvalidated local linear trend"||t.horizon_s!==120||t.confidence_interval!==null||c.latest===null||c.available<6||![t.estimate,t.persistence,t.slope_per_min].every(finite)||t.persistence!==c.latest)throw Error("Saved trend is invalid.");
    trend={method:t.method,horizon_s:120,estimate:t.estimate,persistence:t.persistence,slope_per_min:t.slope_per_min,confidence_interval:null};
  }
  channels.push({...base,state,available:c.available,missing:c.missing,latest:c.latest,min:c.min,max:c.max,mean:c.mean,thresholds:{...th},breaches:c.breach_count,trend});
 }
 if(channels.every(c=>c.state==="not_recorded"))throw Error("No recorded channels.");
 const tasks=(v.tasks||[]).filter(t=>t.reportId===e.id).map(t=>{
  const c=channels.find(c=>c.key===t.channel);
  if(!c||c.breaches!==t.breaches||t.source!==r.source||!["open","in_progress","closed"].includes(t.status)||!safeDate(t.updatedAt))throw Error("Linked task reference is inconsistent.");
  return {channel:t.channel,status:t.status,breaches:t.breaches,updated_at:new Date(t.updatedAt).toISOString()};
 });
 const recorded=channels.filter(c=>c.state!=="not_recorded"),missing=recorded.reduce((a,c)=>a+c.missing,0),available=recorded.reduce((a,c)=>a+c.available,0);
 return {schema:"healthcar.vehicle_measurement_report.v1",vehicle_alias:v.name,report_saved_at:new Date(e.savedAt).toISOString(),source:r.source,rows:r.rows,duration_s:r.duration_s,summary:{recorded_channels:recorded.length,latest_available_channels:recorded.filter(c=>c.latest!==null).length,available_channel_values:available,missing_channel_values:missing,channel_value_completeness_pct:100*available/(available+missing),limit_breach_measurements:recorded.reduce((a,c)=>a+c.breaches,0),channels_with_breaches:recorded.filter(c=>c.breaches>0).length,linked_open_tasks:tasks.filter(t=>t.status!=="closed").length},channels,tasks,field_validated:false,trained_model_inference:false,qualification:"Saved measurements and user-defined limits only. Breaches count channel measurements, not unique incidents. Trend is unvalidated extrapolation, not ML or physical failure prediction. Closing a task does not certify safety. Research models, live sessions, other reports and private notes excluded."};
}
function compare(vehicles,vehicleId,referenceId,currentId){
 if(!referenceId||!currentId||referenceId===currentId)throw Error("Choose two distinct saved reports.");
 const reference=build(vehicles,vehicleId,referenceId),current=build(vehicles,vehicleId,currentId);
 if(reference.source!==current.source)throw Error("Choose reports with the same source type. Illustrative and uploaded measurements cannot be mixed.");
 const difference=(a,b)=>finite(a)&&finite(b)&&finite(b-a)?b-a:null;
 const fraction=(c,rows)=>c.available===null?null:100*c.available/rows;
 const sameLimits=(a,b)=>a!==null&&b!==null&&Object.keys(a).length>0&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&a[k]===b[k]);
 const channels=current.channels.map((b,i)=>{
  const a=reference.channels[i],limits=sameLimits(a.thresholds,b.thresholds);
  const rate=c=>c.available>0?100*c.breaches/c.available:null;
  const x=fraction(a,reference.rows),y=fraction(b,current.rows);
  return {key:b.key,name:b.name,unit:b.unit,reference_latest:a.latest,current_latest:b.latest,latest_delta:difference(a.latest,b.latest),
   reference_mean:a.mean,current_mean:b.mean,mean_delta:difference(a.mean,b.mean),
   reference_state:a.state,current_state:b.state,reference_completeness_pct:x,current_completeness_pct:y,completeness_delta_pp:difference(x,y),
   identical_configured_limits:limits,reference_breach_rate_pct:limits?rate(a):null,current_breach_rate_pct:limits?rate(b):null,
   breach_rate_delta_pp:limits?difference(rate(a),rate(b)):null};
 });
 const summary=r=>({saved_at:r.report_saved_at,rows:r.rows,duration_s:r.duration_s,recorded_channels:r.summary.recorded_channels});
 return {schema:"healthcar.saved_report_comparison.v1",vehicle_alias:current.vehicle_alias,source:current.source,reference:summary(reference),current:summary(current),channels,field_validated:false,trained_model_inference:false,
 qualification:"Descriptive differences: current minus reference, not chronological trends or fault probabilities. Save times are not acquisition times. Reports may overlap or have different driving conditions, durations and sensor sampling. Missing values stay null. Breach-rate differences require identical configured user limits and available values; not comparable safety outcomes. No raw CSV, report IDs or notes."};
}
return {build,compare};
});
