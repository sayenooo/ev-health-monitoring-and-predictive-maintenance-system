/* Saved-report alert context; no new fault inference or background notification. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./alerts.js"),require("./reports.js"),require("./monitoring_timeline.js"));else root.HealthCarCockpitAlerts=factory(root.HealthCarAlerts,root.HealthCarReports,root.HealthCarTimeline)})(typeof globalThis!=="undefined"?globalThis:this,function(A,R,T){
function build(vehicles,id,reportId=null){
 const d=A.build(vehicles,id),v=vehicles.find(x=>x.id===id),timelines=new Map();
 const groups=d.groups.map(g=>{
  if(!timelines.has(g.report_id)){try{const e=v.reports.find(e=>e.id===g.report_id);timelines.set(g.report_id,T.build(e.report,R.build(vehicles,id,e.id)))}catch(e){timelines.set(g.report_id,null)}}
  const t=timelines.get(g.report_id),points=t?t.frames.filter(x=>x.states[g.channel]==="review").map(x=>({t_s:x.t_s,value:x.values[g.channel]})):[];
  return {...g,selected_report:g.report_id===reportId,display_points:points.length,last_displayed_deviation:points.at(-1)||null,display_history_available:!!t,downsampled:t?.sampled??null};
 });
 return {...d,groups,counts:{groups:groups.length,selected_report:groups.filter(g=>g.selected_report).length,latest_breach:groups.filter(g=>g.state==="latest_breach").length,unassigned:groups.filter(g=>g.task_status==="not_created").length}};
}
function filter(d,options={}){return A.filter(d.groups,options).filter(g=>options.scope!=="selected"||g.selected_report)}
function exportData(d){return {...A.exportData(d),schema:"healthcar.cockpit_alert_context.v1",counts:d.counts,display_qualification:"Display deviation timestamps are derived only from retained validated chart points; not an exhaustive event list."}}
return {build,filter,exportData};
});
