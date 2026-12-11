/* Deterministic review of a validated single-report snapshot. No vehicle commands. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarSystemCheck=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
const keys=["battery_v","motor_vibration_rms","inverter_temp_c","coolant_temp_c","charging_kw"];
const finite=Number.isFinite;
function check(report,preview=false){
 if(!report||report.schema!=="healthcar.vehicle_measurement_report.v1"||report.field_validated!==false||report.trained_model_inference!==false||!["Illustrative simulated sample — not real EV telemetry","Uploaded CSV — user-provided measurements"].includes(report.source)||!Array.isArray(report.channels)||report.channels.length!==5||!Number.isInteger(report.rows)||report.rows<1)throw Error("Select a valid measurement report first.");
 if(preview&&!report.source.startsWith("Illustrative"))throw Error("Invalid preview source.");
 const rows=keys.map(key=>{
  const matches=report.channels.filter(c=>c.key===key);
  if(matches.length!==1)throw Error("Invalid channel inventory.");
  const c=matches[0],recorded=c.state!=="not_recorded";
  if(!["not_recorded","unavailable","review","within_user_limits","not_configured"].includes(c.state)||typeof c.name!=="string"||typeof c.unit!=="string"||!(c.latest===null||finite(c.latest)))throw Error("Invalid channel state.");
  if(recorded&&(!Number.isInteger(c.available)||!Number.isInteger(c.missing)||c.available<0||c.missing<0||c.available+c.missing!==report.rows||!Number.isInteger(c.breaches)||c.breaches<0||c.breaches>c.available))throw Error("Invalid measurement counts.");
  if(!recorded&&(c.latest!==null||c.available!==null||c.missing!==null||c.breaches!==null||c.trend!==null))throw Error("Unexpected unrecorded measurements.");
  const latestMissing=c.latest===null,breach=c.breaches>0;
  const state=breach?"review":latestMissing?"missing":c.state==="not_configured"?"unconfigured":"within_limits";
  if(c.state==="review"&&!breach)throw Error("Inconsistent review state.");
  const linked=report.tasks.filter(t=>t.channel===key);
  if(linked.length>1)throw Error("Duplicate linked task.");
  return {key,name:c.name,unit:c.unit,state,measurement_state:c.state,latest:c.latest,available:c.available,missing:c.missing,breaches:c.breaches,completeness_pct:recorded?100*c.available/report.rows:null,trend:c.trend?{estimate:c.trend.estimate,horizon_s:c.trend.horizon_s,method:c.trend.method}:null,task_status:linked[0]?.status||"not_created",guidance:breach?(latestMissing?"Review earlier deviations and obtain missing latest value.":"Review recorded deviations and configured limits."):latestMissing?"Obtain the required measurement; no current conclusion.":state==="unconfigured"?"No configured boundary assessment.":"No recorded deviation from the configured user limits."};
 });
 const counts={review:0,missing:0,unconfigured:0,within_limits:0};
 for(const c of rows)counts[c.state]++;
 return {schema:"healthcar.system_check.v1",vehicle_alias:report.vehicle_alias,source:report.source,report_saved_at:preview?null:report.report_saved_at,preview:!!preview,rows:report.rows,counts,components:rows,field_validated:false,trained_model_inference:false,qualification:"Review of a single saved report or explicitly synthetic preview, not a physical diagnostic scan. Counts are component groups, not unique faults. Local extrapolation has no validated uncertainty. No safety clearance or vehicle control."};
}
return {check};
});
