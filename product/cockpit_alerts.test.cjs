const test=require("node:test"),assert=require("node:assert/strict"),A=require("./cockpit_alerts.js");
const source="Uploaded CSV — user-provided measurements",c={unit:"V",latest:380,available:3,missing:0,state:"review",min:370,max:380,mean:376,thresholds:{max:375},breach_count:2,trend:null,series:[[0,370],[10,378],[20,380]]};
const r={source,rows:3,duration_s:20,field_validated:false,trained_model_inference:false,channels:{battery_v:c}};
const e={id:"r",savedAt:1000,report:r},v={id:"v",name:"EV",reports:[e],tasks:[]};
test("source-bound alert context matches retained timeline exactly",()=>{const d=A.build([v],"v","r");assert.equal(d.counts.groups,1);assert.equal(d.groups[0].display_points,2);assert.deepEqual(d.groups[0].last_displayed_deviation,{t_s:20,value:380});assert.equal(d.groups[0].selected_report,true);assert.equal(A.filter(d,{scope:"selected"}).length,1)});
test("invalid series does not erase validated full-report review count",()=>{const d=A.build([{...v,reports:[{...e,report:{...r,channels:{battery_v:{...c,series:[]}}}}]}],"v");assert.equal(d.groups[0].breaches,2);assert.equal(d.groups[0].display_history_available,false);assert.equal(d.groups[0].last_displayed_deviation,null)});
test("no cross vehicle groups and no report identifiers in exported context",()=>{const d=A.build([v,{...v,id:"other"}],"v");assert.equal(d.groups.length,1);assert.equal(A.filter(d,{scope:"selected"}).length,0);const x=A.exportData(d);assert.equal(x.field_validated,false);assert.equal(x.groups[0].report_id,undefined);assert.equal(A.build([v],"missing").groups.length,0)});

test("review workflow, newest and selected ordering preserve filters and input",()=>{
 const group=(id,task_status,state,report_saved_at,selected_report=false,channel="battery_v")=>({report_id:id,task_status,state,report_saved_at,selected_report,channel});
 const groups=[
 group("closed","closed","latest_breach","2026-12-11T12:00:00Z",true),
 group("earlier","not_created","earlier_breach","2026-12-11T11:00:00Z"),
 group("open","open","latest_breach","2026-12-11T10:00:00Z"),
 group("latest","not_created","latest_breach","2026-12-11T09:00:00Z"),
 group("missing","not_created","latest_missing","2026-12-11T08:00:00Z",false,"coolant_temp_c")
 ];
 const d={groups},ids=rows=>rows.map(g=>g.report_id);
 assert.deepEqual(ids(A.filter(d)),["latest","missing","earlier","open","closed"]);
 assert.deepEqual(ids(A.filter(d,{order:"newest"})),["closed","earlier","open","latest","missing"]);
 assert.deepEqual(ids(A.filter(d,{order:"selected_first"})),["closed","latest","missing","earlier","open"]);
 assert.deepEqual(ids(A.filter(d,{task:"not_created",channel:"battery_v",order:"newest"})),["earlier","latest"]);
 assert.deepEqual(ids(A.filter(d,{scope:"selected"})),["closed"]);
 assert.deepEqual(ids(groups),["closed","earlier","open","latest","missing"]);
});
