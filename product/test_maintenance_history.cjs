// Test persisted task history, legacy compatibility and queue behavior with mock storage.
const A=require("./garage.js");
function checks(A){
 const key="healthcar.garage.v1",s=new Map(),storage={getItem:k=>s.get(k)??null,setItem:(k,v)=>s.set(k,v),removeItem:k=>s.delete(k)};
 const uploaded="Uploaded CSV — user-provided measurements",sample="Illustrative simulated sample — not real EV telemetry";
 const makeReport=(source,channel)=>({rows:3,source,field_validated:false,trained_model_inference:false,channels:{[channel]:{series:[[0,1],[1,2]],recent_breaches:[],breach_count:1}}});
 const results=[];const check=(name,ok)=>{if(!ok)throw Error(name);results.push(name)};
 let g=A.create(storage);const v=g.add("Test EV");g.save(v,makeReport(uploaded,"coolant_temp_c"));const report=g.history(v)[0].id;const task=g.createTask(v,report,"coolant_temp_c");
 const read=()=>g.tasks(v).find(x=>x.id===task);
 check("creation event recorded",read().events.length===1&&read().events[0].from===null&&read().events[0].to==="open");
 g.updateTask(v,task,"in_progress","first");g.updateTask(v,task,"closed","second");
 check("status transition sequence",read().events.map(e=>e.to).join(",")==="open,in_progress,closed");
 g.updateTask(v,task,"closed","changed note");check("note-only edit adds no transition",read().events.length===3&&read().note==="changed note");
 g=A.create(storage);check("history survives reload",!g.warning&&read().events.length===3);
 const state=JSON.parse(storage.getItem(key));delete state.vehicles[0].tasks[0].events;storage.setItem(key,JSON.stringify(state));g=A.create(storage);
 check("legacy record loads without invented history",!g.warning&&read().events===undefined);
 g.updateTask(v,task,"open","legacy reopened");check("legacy history starts at next transition",read().events.length===1&&read().events[0].from==="closed"&&read().events[0].to==="open");
 for(let i=0;i<34;i++)g.updateTask(v,task,i%2===0?"closed":"open","");check("retention cap and consistent chain",read().events.length===30&&A.validTaskEvents(read()));
 g.save(v,makeReport(sample,"battery_v"));const sampleReport=g.history(v)[0].id;g.createTask(v,sampleReport,"battery_v");
 check("source and component filters",A.taskView(g.tasks(v),{source:"illustrative",channel:"battery_v"}).length===1&&A.taskView(g.tasks(v),{source:"uploaded",channel:"coolant_temp_c"}).length===1);
 const original=g.tasks(v);const testRows=[{...original[0],id:"closed",status:"closed",createdAt:20,updatedAt:30},{...original[1],id:"open",status:"open",createdAt:10,updatedAt:10}];
 check("open first sort",A.taskView(testRows,{order:"open_first"})[0].id==="open"&&testRows[0].id==="closed");
 check("time sort",A.taskView(testRows,{order:"created"})[0].id==="closed"&&A.taskView(testRows)[0].id==="closed");
 check("invalid history rejected",!A.validTaskEvents({...read(),events:[{at:1,from:"open",to:"closed"},{at:2,from:"open",to:"in_progress"}]}));
 g.removeReport(v,report);check("task history survives report deletion",read().events.length===30&&!g.history(v).some(x=>x.id===report));
 const other=g.add("Other EV");check("vehicle isolation",g.tasks(other).length===0&&g.tasks(v).length===2);
 const stale=A.create(storage);g.updateTask(v,task,"closed","fresh");let denied=false;try{stale.updateTask(v,task,"open","stale")}catch(e){denied=e.message.includes("another tab")};check("stale concurrent edit rejected",denied);
 return results;
}
const results=checks(A);
console.log(JSON.stringify({passed:results.length,checks:results,scope:"mock storage; not browser E2E"},null,2));
