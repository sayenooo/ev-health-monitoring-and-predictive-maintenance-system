/* Deterministic, report-bound review queue, never an urgency or safety classifier. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./reports.js"));else root.HealthCarMaintenanceAssistant=factory(root.HealthCarReports)})(typeof globalThis!=="undefined"?globalThis:this,function(Reports){
const order={latest_breach:0,latest_missing:1,earlier_breach:2};
function build(vehicles,vehicleId,selectedReportId=null){
 const v=vehicles.find(v=>v.id===vehicleId);if(!v)throw Error("Select a local vehicle.");
 const rows=[],history=[],invalidReports=[],tasks=v.tasks||[];
 const valid=new Map();
 for(const e of v.reports){
  try{const d=Reports.build(vehicles,vehicleId,e.id);valid.set(e.id,d);for(const c of d.channels){
   if(!(c.breaches>0))continue;
   const linked=tasks.filter(t=>t.reportId===e.id&&t.channel===c.key);if(linked.length>1)throw Error("Duplicate task references.");
   const task=linked[0],reason=c.latest===null?"latest_missing":c.state==="review"?"latest_breach":"earlier_breach";
   rows.push({report_id:e.id,report_saved_at:d.report_saved_at,source:d.source,selected_report:e.id===selectedReportId,channel:c.key,name:c.name,unit:c.unit,latest:c.latest,thresholds:c.thresholds,breaches:c.breaches,available:c.available,missing:c.missing,reason,task_status:task?.status||"not_created",guidance:reason==="latest_missing"?"Recover missing latest measurement and review earlier deviations.":reason==="latest_breach"?"Review the recorded value against the configured boundary; verify units and measurement context.":"Review the earlier deviations and operating context; later values do not establish safety."});
  }}catch(e2){valid.delete(e.id);invalidReports.push(e.id);for(let i=rows.length-1;i>=0;i--)if(rows[i].report_id===e.id)rows.splice(i,1)}
 }
 for(const t of tasks){
  const d=valid.get(t.reportId),exists=v.reports.some(e=>e.id===t.reportId);
  history.push({channel:t.channel,status:t.status,source:t.source,breaches:t.breaches,created_at:new Date(t.createdAt).toISOString(),updated_at:new Date(t.updatedAt).toISOString(),report_id:t.reportId,report_saved_at:d?.report_saved_at||null,reference:d?"validated_report":exists?"invalid_report":"removed_report"});
 }
 const queue=rows.filter(r=>r.task_status!=="closed").sort((a,b)=>Number(b.selected_report)-Number(a.selected_report)||order[a.reason]-order[b.reason]||b.report_saved_at.localeCompare(a.report_saved_at)||a.channel.localeCompare(b.channel));
 history.sort((a,b)=>b.updated_at.localeCompare(a.updated_at));
 return {schema:"healthcar.maintenance_assistant.v1",vehicle_alias:v.name,counts:{pending_signals:queue.length,without_task:queue.filter(x=>x.task_status==="not_created").length,open_tasks:history.filter(x=>x.status!=="closed").length,closed_tasks:history.filter(x=>x.status==="closed").length,invalid_reports:invalidReports.length},queue,history,field_validated:false,trained_model_inference:false,qualification:"Worklist order: selected report first, latest recorded breach, missing latest with earlier breaches, earlier breach, then saved time. Not a severity, fault probability or urgency ranking. Counts may overlap across reports. Closed tasks are user workflow records, not proof of completed physical service. Local storage only; notes excluded."};
}
function filter(rows,channel="all"){return rows.filter(r=>channel==="all"||r.channel===channel)}
function exportData(d){const strip=({report_id,...row})=>row;return {...d,queue:d.queue.map(strip),history:d.history.map(strip)}}
return {build,filter,exportData};
});
