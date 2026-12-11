/* Derived review queue: one group per saved report/channel, never a fault event. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./reports.js"));else root.HealthCarAlerts=factory(root.HealthCarReports)})(typeof globalThis!=="undefined"?globalThis:this,function(Reports){
function build(vehicles,id){
 const v=vehicles.find(x=>x.id===id);
 if(!v)return {vehicle_alias:null,groups:[],invalid_reports:0,report_count:0,orphan_task_count:0};
 const groups=[];let invalid=0;
 for(const e of v.reports){
  try{
   const r=Reports.build(vehicles,id,e.id),pending=[];
   for(const c of r.channels){
    if(!(c.breaches>0))continue;
    const matches=(v.tasks||[]).filter(t=>t.reportId===e.id&&t.channel===c.key);
    if(matches.length>1)throw Error("Duplicate task reference.");
    const t=matches[0];
    const state=c.state==="review"?"latest_breach":c.state==="unavailable"?"latest_missing":"earlier_breach";
    pending.push({report_id:e.id,report_saved_at:r.report_saved_at,source:r.source,channel:c.key,name:c.name,unit:c.unit,breaches:c.breaches,latest:c.latest,thresholds:c.thresholds,state,task_status:t?t.status:"not_created"});
   }
   groups.push(...pending);
  }catch(e){invalid++}
 }
 groups.sort((a,b)=>b.report_saved_at.localeCompare(a.report_saved_at)||a.channel.localeCompare(b.channel));
 return {vehicle_alias:v.name,groups,invalid_reports:invalid,report_count:v.reports.length,orphan_task_count:(v.tasks||[]).filter(t=>!v.reports.some(e=>e.id===t.reportId)).length};
}
function filter(groups,{channel="all",state="all",task="all"}={}){
 return groups.filter(g=>(channel==="all"||g.channel===channel)&&(state==="all"||g.state===state)&&(task==="all"||g.task_status===task));
}
function queueView(groups,{channel="all",state="all",task="all",source="all",order="newest"}={}){
 const rows=filter(groups,{channel,state,task}).filter(g=>source==="all"||(source==="uploaded"&&g.source==="Uploaded CSV — user-provided measurements")||(source==="illustrative"&&g.source==="Illustrative simulated sample — not real EV telemetry"));
 const newest=(a,b)=>b.report_saved_at.localeCompare(a.report_saved_at)||a.channel.localeCompare(b.channel);
 const rank=g=>g.task_status==="not_created"?0:g.task_status==="open"?1:g.task_status==="in_progress"?2:3;
 return rows.sort((a,b)=>order==="unassigned"?rank(a)-rank(b)||newest(a,b):order==="breaches"?b.breaches-a.breaches||newest(a,b):newest(a,b));
}
function reportLink(reportId,channel){
 if(typeof reportId!=="string"||!reportId||typeof channel!=="string")throw Error("Invalid report reference");
 return "/reports#report="+encodeURIComponent(reportId)+"&channel="+encodeURIComponent(channel);
}
function exportData(data){return {schema:"healthcar.local_review_queue.v1",vehicle_alias:data.vehicle_alias,report_count:data.report_count,invalid_reports:data.invalid_reports,orphan_task_count:data.orphan_task_count,groups:data.groups.map(({report_id,...g})=>g),qualification:"One group per saved report and channel; counts may overlap between reports, not unique incidents. Latest refers to that saved report, not current vehicle state. No push notifications, fault diagnosis or safety warning. No research or live-stream events, notes or raw CSV.",field_validated:false,trained_model_inference:false}}
return {build,filter,queueView,reportLink,exportData};
});
