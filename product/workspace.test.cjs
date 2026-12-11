const test=require("node:test"),assert=require("node:assert/strict"),{summarize}=require("./workspace.js");
const r={source:"Illustrative simulated sample — not real EV telemetry",rows:4,field_validated:false,trained_model_inference:false,channels:{battery_v:{latest:371,state:"review",breach_count:2},coolant_temp_c:{latest:null,state:"unavailable",breach_count:0}}};
const a={id:"a",name:"EV A",reports:[{savedAt:100,report:r}],tasks:[{status:"open"},{status:"in_progress"},{status:"closed"}]},b={id:"b",name:"EV B",reports:[],tasks:[]};
test("single vehicle context",()=>{let s=summarize([a,b],"a");assert.equal(s.name,"EV A");assert.equal(s.breaches,2);assert.equal(s.openTasks,2);assert.equal(s.channels,1);assert.equal(s.components.battery_v.value,371);assert.match(s.source,/Illustrative/);assert.equal(summarize([a,b],"b").components.battery_v.value,null)});
test("missing and no selected vehicle",()=>{let s=summarize([a,b],null);assert.equal(s.name,null);assert.equal(s.breaches,null);assert.equal(s.components.battery_v.state,"unavailable");assert.equal(summarize([b],"b").channels,null)});
test("provenance must be accepted",()=>{let s=summarize([{...a,reports:[{report:{...r,source:"unknown"}}]}],"a");assert.equal(s.source,null);assert.equal(s.breaches,null)});
test("no carry forward from older report",()=>{let s=summarize([{...a,reports:[{savedAt:200,report:{...r,channels:{}}},...a.reports]}],"a");assert.equal(s.components.battery_v.value,null);assert.equal(s.channels,0)});

test("driver next step prioritizes actual records and preserves uncertainty",()=>{
 const {nextStep}=require("./workspace.js");
 assert.equal(nextStep({name:null}).href,"#garage");
 assert.equal(nextStep({name:"A",source:null}).href,"#ingestion");
 assert.equal(nextStep({name:"A",source:"sample",breaches:null}).href,"/reports");
 assert.equal(nextStep({name:"A",source:"sample",breaches:2}).href,"/alerts");
 assert.equal(nextStep({name:"A",source:"sample",breaches:0,openTasks:1}).href,"/maintenance");
 const done=nextStep({name:"A",source:"sample",breaches:0,openTasks:0});
 assert.equal(done.href,"/reports");
 assert.ok(done.note.includes("does not certify"));
});
