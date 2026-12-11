/* Historical display points only. No interpolation, full-event reconstruction or diagnosis. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory();else root.HealthCarTimeline=factory()})(typeof globalThis!=="undefined"?globalThis:this,function(){
const keys=["battery_v","motor_vibration_rms","inverter_temp_c","coolant_temp_c","charging_kw"],finite=Number.isFinite;
function build(report,summary){
 if(!report||!summary||summary.schema!=="healthcar.vehicle_measurement_report.v1"||summary.field_validated!==false||summary.trained_model_inference!==false||report.source!==summary.source||report.rows!==summary.rows||!Array.isArray(summary.channels))throw Error("Select a validated report.");
 const n=report.rows,stride=Math.max(1,Math.ceil(n/400)),expected=Math.ceil(n/stride)+((n-1)%stride?1:0);
 let times=null;const series={},limits={};
 for(const k of keys){
  const c=summary.channels.find(x=>x.key===k),raw=report.channels?.[k];
  if(!c)throw Error("Missing channel inventory");
  if(c.state==="not_recorded"){if(raw)throw Error("Inconsistent channel inventory");continue}
  if(!raw||!Array.isArray(raw.series)||raw.series.length!==expected||raw.series.length>401)throw Error("Saved display series unavailable or invalid.");
  const a=raw.series;let prev=-1;
  for(const p of a){if(!Array.isArray(p)||p.length!==2||!finite(p[0])||p[0]<0||p[0]<=prev||!(p[1]===null||finite(p[1])&&p[1]>=c.min&&p[1]<=c.max&&c.available>0))throw Error("Invalid display point");prev=p[0]}
  if(a.at(-1)[1]!==c.latest)throw Error("Display endpoint mismatch");
  const t=a.map(p=>p[0]);if(times&&t.some((v,i)=>v!==times[i]))throw Error("Channel timestamps do not align");
  times=t;series[k]=a.map(p=>p.slice());limits[k]=c.thresholds;
 }
 if(!times||Math.abs(times.at(-1)-times[0]-summary.duration_s)>1e-6)throw Error("Display duration mismatch");
 const frames=times.map((t,i)=>{const values={},states={};for(const k of keys){const v=series[k]?.[i]?.[1]??null,rule=limits[k]||{};values[k]=v;states[k]=v===null?"missing":!Object.keys(rule).length?"unconfigured":(("min" in rule&&v<rule.min)||("max" in rule&&v>rule.max))?"review":"within_limits"}return {t_s:t,values,states,review_channels:keys.filter(k=>states[k]==="review")}});
 return {source:summary.source,rows:n,stride,frames,series,limits,sampled:n!==frames.length,full_breach_count:summary.summary.limit_breach_measurements,qualification:"Display points only. Missing values are not interpolated. Playback uses a fixed display step, not original elapsed timing. Full-report breach count includes rows omitted from the display."};
}
function frame(t,index){if(!t||!Number.isInteger(index)||index<0||index>=t.frames.length)throw Error("Invalid timeline index");return t.frames[index]}
return {build,frame};
});
