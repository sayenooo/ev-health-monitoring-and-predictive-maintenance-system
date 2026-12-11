// Cross-module workflow with synthetic reports and mock localStorage.
const G=require("./garage.js");
const R=require("./reports.js");
const A=require("./alerts.js");
const T=require("./monitoring_timeline.js");
const C=require("./cockpit_alerts.js");
const M=require("./maintenance_assistant.js");
const P=require("./predictive.js");
function integration(G,R,A,T,C,M,P){
 const store=new Map(),storage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)};
 const source="Uploaded CSV — user-provided measurements";
 function channel(unit,values,thresholds){const available=values.filter(v=>v!==null),latest=values.at(-1),breach=v=>("min" in thresholds&&v<thresholds.min)||("max" in thresholds&&v>thresholds.max);return {unit,latest,available:available.length,missing:values.length-available.length,min:available.length?Math.min(...available):null,max:available.length?Math.max(...available):null,mean:available.length?available.reduce((a,b)=>a+b,0)/available.length:null,thresholds,breach_count:available.filter(breach).length,state:latest===null?"unavailable":!Object.keys(thresholds).length?"not_configured":breach(latest)?"review":"within_user_limits",trend:null,series:values.map((v,i)=>[i*10,v]),recent_breaches:values.flatMap((v,i)=>v!==null&&breach(v)?[{t_s:i*10,value:v}]:[])}}
 const report=(values,sourceType=source)=>({rows:4,duration_s:30,source:sourceType,field_validated:false,trained_model_inference:false,channels:{coolant_temp_c:channel("°C",values,{max:40}),battery_v:channel("V",[370,369,null,368],{}),charging_kw:channel("kW",[0,0,0,0],{})}});
 const results=[];const check=(n,b)=>{if(!b)throw Error(n);results.push(n)},reject=fn=>{try{fn();return false}catch(e){return true}};
 let g=G.create(storage);const v=g.add("Integration EV");
 g.save(v,report([38,41,42,43]));const first=g.history(v)[0].id;
 let d=R.build(g.list(),v,first);
 check("saved report validates across garage and reports",d.summary.limit_breach_measurements===3&&d.summary.recorded_channels===3);
 let a=A.build(g.list(),v);check("report deviations become exactly one alert group",a.groups.length===1&&a.groups[0].report_id===first&&a.groups[0].breaches===3);
 const timeline=T.build(g.history(v)[0].report,d);
 check("timeline tracks exact retained deviations",timeline.frames.length===4&&timeline.frames[1].states.coolant_temp_c==="review"&&timeline.frames[0].states.coolant_temp_c==="within_limits");
 check("missing sample not interpolated",T.frame(timeline,2).values.battery_v===null&&T.frame(timeline,2).states.battery_v==="missing");
 let c=C.build(g.list(),v,first);check("cockpit alert context matches reports",c.groups[0].last_displayed_deviation.t_s===30&&c.groups[0].display_points===3&&c.groups[0].selected_report);
 let m=M.build(g.list(),v,first);check("maintenance worklist starts unassigned",m.counts.without_task===1&&m.queue.length===1);
 const task=g.createTask(v,first,"coolant_temp_c");check("duplicate task prevented",reject(()=>g.createTask(v,first,"coolant_temp_c")));
 check("alert links task",A.build(g.list(),v).groups[0].task_status==="open");
 g.updateTask(v,task,"in_progress","review fixture");check("report and cockpit see same status",R.build(g.list(),v,first).tasks[0].status==="in_progress"&&C.build(g.list(),v,first).groups[0].task_status==="in_progress");
 g.updateTask(v,task,"closed","closed fixture");check("closed task removed from pending worklist",M.build(g.list(),v,first).queue.length===0&&A.build(g.list(),v).groups[0].task_status==="closed");
 g=G.create(storage);check("reload preserves task event chain",g.tasks(v)[0].events.map(e=>e.to).join(",")==="open,in_progress,closed");
 g.save(v,report([37,38,39,null]));const second=g.history(v)[0].id;
 const cmp=R.compare(g.list(),v,first,second),thermal=cmp.channels.find(x=>x.key==="coolant_temp_c");
 check("comparison handles missing latest and rate difference",thermal.latest_delta===null&&thermal.mean_delta===-3&&thermal.breach_rate_delta_pp===-75);
 check("local descriptive report cannot be promoted to trained inference",P.local(d.channels.find(x=>x.key==="coolant_temp_c"))===null&&reject(()=>P.historical("thermal",{})));
 g.save(v,report([38,41,42,43],"Illustrative simulated sample — not real EV telemetry"));const sim=g.history(v)[0].id;
 check("illustrative comparison rejected",reject(()=>R.compare(g.list(),v,first,sim)));
 check("alert source filter excludes illustrative",A.queueView(A.build(g.list(),v).groups,{source:"uploaded"}).length===1);
 check("export omits notes and report IDs",!JSON.stringify(A.exportData(A.build(g.list(),v))).includes('"report_id"')&&!JSON.stringify(M.exportData(M.build(g.list(),v))).includes("closed fixture"));
 g.removeReport(v,first);check("orphan task persists, deleted alert disappears",A.build(g.list(),v).orphan_task_count===1&&M.build(g.list(),v).history[0].reference==="removed_report"&&g.tasks(v)[0].events.length===3);
 check("deleted comparison blocked",reject(()=>R.compare(g.list(),v,first,second)));
 const other=g.add("Second EV");check("vehicle isolation across report, alert and task",A.build(g.list(),other).groups.length===0&&M.build(g.list(),other).history.length===0&&reject(()=>R.build(g.list(),other,second)));
 return results;
}
const results=integration(G,R,A,T,C,M,P);
console.log(JSON.stringify({passed:results.length,checks:results,scope:"synthetic reports; mock storage; not browser or field validation"},null,2));
