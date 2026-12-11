// Alert queue sorting, filtering and local report link tests.
const A=require("./alerts.js");
function checks(A){
 const uploaded="Uploaded CSV — user-provided measurements",sample="Illustrative simulated sample — not real EV telemetry";
 const groups=[{report_id:"a",report_saved_at:"2026-12-10",channel:"battery_v",source:uploaded,task_status:"closed",state:"earlier_breach",breaches:20},{report_id:"b",report_saved_at:"2026-12-09",channel:"coolant_temp_c",source:uploaded,task_status:"not_created",state:"latest_breach",breaches:3},{report_id:"c",report_saved_at:"2026-12-11",channel:"battery_v",source:sample,task_status:"open",state:"latest_missing",breaches:7}];
 const results=[];const check=(name,condition)=>{if(!condition)throw Error(name);results.push(name)};
 const ids=rows=>rows.map(g=>g.report_id).join(",");
 check("newest",ids(A.queueView(groups))==="c,a,b");
 check("unassigned order",ids(A.queueView(groups,{order:"unassigned"}))==="b,c,a");
 check("breach count order",ids(A.queueView(groups,{order:"breaches"}))==="a,c,b");
 check("uploaded filter",ids(A.queueView(groups,{source:"uploaded"}))==="a,b");
 check("illustrative filter",ids(A.queueView(groups,{source:"illustrative"}))==="c");
 check("combined filters",ids(A.queueView(groups,{source:"uploaded",channel:"coolant_temp_c",task:"not_created",state:"latest_breach"}))==="b");
 check("no matches",A.queueView(groups,{source:"uploaded",state:"latest_missing"}).length===0);
 check("input order unchanged",ids(groups)==="a,b,c");
 const url=A.reportLink("a & #?","coolant_temp_c");
 check("exact fragment navigation",url==="/reports#report=a%20%26%20%23%3F&channel=coolant_temp_c");
 let rejected=false;try{A.reportLink("","battery_v")}catch(e){rejected=true}
 check("empty reference rejected",rejected);return results;
}
console.log(JSON.stringify({passed:checks(A).length,scope:"pure queue functions; no browser E2E"},null,2));
