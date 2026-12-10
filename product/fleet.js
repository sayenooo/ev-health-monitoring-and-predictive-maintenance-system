/* Browser-local vehicle inventory, no health ranking or cross-vehicle inference. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./reports.js"));else root.HealthCarFleet=factory(root.HealthCarReports)})(typeof globalThis!=="undefined"?globalThis:this,function(Reports){
function build(vehicles,active){
 const rows=vehicles.map(v=>{
  const tasks=v.tasks||[],counts={open:0,in_progress:0,closed:0};
  for(const t of tasks){if(Object.hasOwn(counts,t.status))counts[t.status]++}
  const entry=v.reports[0];let report=null,status="no_report";
  if(entry){try{report=Reports.build(vehicles,v.id,entry.id);status=report.summary.latest_available_channels===0?"latest_missing":report.summary.limit_breach_measurements>0?"recorded_breaches":"measurements_available"}catch(e){status="invalid_report"}}
  return {id:v.id,alias:v.name,model:v.model,selected:v.id===active,report_count:v.reports.length,status,task_counts:counts,orphan_tasks:tasks.filter(t=>!v.reports.some(e=>e.id===t.reportId)).length,latest:report?{source:report.source,saved_at:report.report_saved_at,rows:report.rows,available_channels:report.summary.latest_available_channels,completeness_pct:report.summary.channel_value_completeness_pct,breach_measurements:report.summary.limit_breach_measurements,channels:report.channels.map(c=>({key:c.key,name:c.name,unit:c.unit,value:c.latest,state:c.state}))}:null};
 });
 return {vehicles:rows,counts:{vehicles:rows.length,with_valid_latest:rows.filter(r=>r.latest!==null).length,with_recorded_breaches:rows.filter(r=>r.latest&&r.latest.breach_measurements>0).length,active_tasks:rows.reduce((n,r)=>n+r.task_counts.open+r.task_counts.in_progress,0)}};
}
function filter(rows,{query="",status="all",tasks="all"}={}){
 const q=query.trim().toLowerCase();return rows.filter(r=>(!q||(r.alias+" "+r.model).toLowerCase().includes(q))&&(status==="all"||r.status===status)&&(tasks==="all"||(tasks==="active"?(r.task_counts.open+r.task_counts.in_progress)>0:(r.task_counts.open+r.task_counts.in_progress)===0)));
}
function exportData(data){return {schema:"healthcar.local_fleet.v1",counts:data.counts,vehicles:data.vehicles.map(({id,selected,...v})=>v),field_validated:false,trained_model_inference:false,qualification:"Browser-local aliases and newest saved report per vehicle, not current vehicle telemetry. Different operating conditions, limits, sources and measurement times prohibit health ranking. Counts are not unique faults. Task counts include historical and deleted-report tasks. No cross-vehicle model inference, team allocation or cloud sync."}}
return {build,filter,exportData};
});
