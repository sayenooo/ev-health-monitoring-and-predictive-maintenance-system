export async function runDashboardTests(html, ledger, original) {
  const check=(ok,msg)=>{if(!ok)throw new Error(msg)};
  const script=html.match(/<script>\n([\s\S]+)<\/script>/)[1];
  const expected=ledger.split("\n").filter(x=>/^\| (Battery|Motor|Inverter|Thermal|Charging) [AB] \|/.test(x)).map(x=>x.split("|").slice(1,-1).map(s=>s.trim()));
  let focused=null;
  class Element {
    constructor(tag){this.tagName=tag;this.children=[];this.textContent="";this.attributes={};this.handlers={}}
    append(...children){this.children.push(...children)}
    replaceChildren(...children){this.children=children}
    setAttribute(k,v){this.attributes[k]=v}
    addEventListener(k,fn){this.handlers[k]=fn}
    focus(){focused=this}
  }
  const elements=Object.fromEntries(["components","modules","cards","file","inventory","status","comparisons","comparison-note","sample","sample-count","prev","next"].map(k=>[k,new Element(k)]));
  const document={createElement:t=>new Element(t),getElementById:k=>elements[k]};
  const app=new Function("document",script+"\nreturn {rows,schema,validateInventory,comparisons,examples,filteredExamples,sampleModules};")(document);
  const results=[];
  function test(name,fn){fn();results.push(name)}
  async function asyncTest(name,fn){await fn();results.push(name)}
  const names=["battery","motor","inverter","thermal","charging"];
  const good={schema_version:app.schema,mode:"post_run_runtime_output_inventory_not_new_inference",status:"passed",fully_integrated:false,full_g5_or_g6_acceptance:false,battery_external_ev_validation:false,physical_failure_probability_produced:false,runtime_streams_bound_to_original_runner:true,files:names.map(component=>({component,records:3,available:2,unavailable:1,notifications:1,sha256_as_consumed:"a".repeat(64)})),total_records:15,total_available:10,total_unavailable:5,total_notifications:5};
  const assertReject=(v)=>{let rejected=false;try{app.validateInventory(v,app.schema)}catch{rejected=true}check(rejected,"Invalid report accepted")};
  test("Exact ten A/B rows match closure ledger",()=>check(expected.length===10&&new Set(expected.map(x=>x[0])).size===10&&JSON.stringify(expected)===JSON.stringify(app.rows),"Evidence drift"));
  test("Initial ten cards",()=>check(elements.cards.children.length===10,"Initial cards"));
  function click(id,label){const button=elements[id].children.find(x=>x.textContent===label);check(button,"Missing filter");button.onclick();const replacement=elements[id].children.find(x=>x.textContent===label);check(replacement.attributes["aria-pressed"]==="true"&&focused===replacement,"Filter focus/pressed")}
  for(const n of ["Battery","Motor","Inverter","Thermal","Charging"]){
    test(n+" filter",()=>{click("components",n);check(elements.cards.children.length===2&&elements.cards.children.every(a=>a.children[1].textContent===n),"Component results")});
    for(const m of ["Monitoring","Prediction"])test(n+" "+m,()=>{click("modules",m);check(elements.cards.children.length===1&&elements.cards.children[0].children[0].textContent.startsWith(m==="Monitoring"?"A /":"B /"),"Module results")});
    click("modules","All");
  }
  test("Reset filters",()=>{click("components","All");check(elements.cards.children.length===10,"Reset")});
  test("Valid structure",()=>check(app.validateInventory(good,app.schema).length===5,"Valid input"));
  const malformed=[
    ["failed status",{...good,status:"failed"}],["wrong schema",{...good,schema_version:"other"}],["wrong mode",{...good,mode:"live"}],["blocked",{...good,do_not_consume:true}],["malformed blocked flag",{...good,do_not_consume:"false"}],
    ["unbound",{...good,runtime_streams_bound_to_original_runner:false}],["full integration inflation",{...good,fully_integrated:true}],["G5/G6 inflation",{...good,full_g5_or_g6_acceptance:true}],["external EV inflation",{...good,battery_external_ev_validation:true}],["physical failure inflation",{...good,physical_failure_probability_produced:true}],
    ["missing component",{...good,files:good.files.slice(1)}],["duplicate component",{...good,files:[good.files[0],...good.files.slice(0,4)]}],["aggregate mismatch",{...good,total_records:16}],
    ["negative count",{...good,files:good.files.map((f,i)=>i?f:{...f,unavailable:-1})}],["fractional count",{...good,files:good.files.map((f,i)=>i?f:{...f,available:1.5})}],
    ["missing count",{...good,files:good.files.map((f,i)=>i?f:{...f,unavailable:null})}],["notifications on unavailable",{...good,files:good.files.map((f,i)=>i?f:{...f,notifications:3})}],["bad hash",{...good,files:good.files.map((f,i)=>i?f:{...f,sha256_as_consumed:"invalid"})}]
  ];
  for(const [n,d] of malformed)test("Reject "+n,()=>assertReject(d));
  const select=(...files)=>elements.file.handlers.change({target:{files}});
  const file=(text,size=100)=>({size,text:async()=>text});
  await asyncTest("Local file renders five rows",async()=>{await select(file(JSON.stringify(good)));check(elements.inventory.children[0].children[1].children.length===5&&elements.status.textContent.startsWith("Local counts loaded"),"Valid upload")});
  await asyncTest("Invalid JSON clears stale data",async()=>{await select(file("{bad"));check(elements.inventory.children.length===0&&elements.status.textContent.startsWith("Unavailable:"),"Invalid JSON")});
  await asyncTest("Oversized file rejected before read",async()=>{let read=false;await select({size:11*1024*1024,text:async()=>{read=true;return ""}});check(!read&&elements.status.textContent.startsWith("Unavailable:"),"File size")});
  await asyncTest("Read error remains unavailable",async()=>{await select({size:5,text:async()=>{throw Error("read failed")}});check(elements.inventory.children.length===0&&elements.status.textContent.includes("read failed"),"Read failure")});
  await asyncTest("Clear selection",async()=>{await select(file(JSON.stringify(good)));await select();check(elements.inventory.children.length===0&&elements.status.textContent.startsWith("No local"),"Clear")});
  await asyncTest("New selection wins over delayed valid file",async()=>{let release;const pending=select({size:100,text:()=>new Promise(resolve=>release=resolve)});await select(file("{bad"));release(JSON.stringify(good));await pending;check(elements.inventory.children.length===0&&elements.status.textContent.startsWith("Unavailable:"),"Stale success")});
  await asyncTest("New selection wins over delayed read failure",async()=>{let reject;const pending=select({size:100,text:()=>new Promise((_,r)=>reject=r)});await select(file(JSON.stringify(good)));reject(Error("old error"));await pending;check(elements.inventory.children.length===1&&elements.status.textContent.startsWith("Local counts loaded"),"Stale failure")});
  test("Ten published baseline pairs",()=>check(app.comparisons.length===10&&elements.comparisons.children.length===10,"Comparison count"));
  test("All comparisons have valid positive same-unit operands",()=>check(app.comparisons.every(x=>x[4]>0&&x[5]>0&&x[3]),"Invalid pair"));
  test("Original saved events match exactly",()=>check(Array.isArray(original)&&JSON.stringify(app.examples.map(({blob,...e})=>e))===JSON.stringify(original),"Source excerpt drift"));
  test("15 original samples, 4 unavailable and 11 tasks",()=>check(app.examples.length===15&&app.examples.filter(e=>e.estimate===null).length===4&&new Set(app.examples.map(e=>e.task)).size===11,"Sample coverage"));
  test("Original flags are not invented",()=>check(app.examples.every(e=>e.notification===false)&&app.examples.filter(e=>e.review===true).length===2,"Warning drift"));
  test("Source sample starts on unavailable BMW warmup",()=>check(elements["sample-count"].textContent==="1 / 15"&&elements.prev.disabled===true&&app.filteredExamples()[0].estimate===null,"Initial sample"));
  test("Next sample uses actual BMW available record",()=>{elements.next.onclick();check(elements["sample-count"].textContent==="2 / 15"&&app.filteredExamples()[1].observed===391.2559,"Navigation")});
  test("Previous sample returns to warmup",()=>{elements.prev.onclick();check(elements["sample-count"].textContent==="1 / 15","Previous")});
  test("Thermal prediction has three horizon comparisons",()=>{click("components","Thermal");click("modules","Prediction");check(elements.comparisons.children.length===3&&app.filteredExamples().length===1&&app.filteredExamples()[0].horizon===30,"Thermal selection")});
  test("Motor monitoring correctly lacks baseline pair",()=>{click("components","Motor");click("modules","Monitoring");check(elements.comparisons.children.length===0&&elements["comparison-note"].textContent.includes("No comparable")&&app.filteredExamples()[0].estimate==="damaged_state","Motor classification")});
  test("Charging expectation belongs to Monitoring A",()=>{click("components","Charging");check(app.filteredExamples().some(e=>e.task==="charging_current_response_expectation")&&app.filteredExamples().every(e=>app.sampleModules[e.task]==="A"),"Charging mapping")});
  test("Battery prediction retains lab clock and origin observation",()=>{click("components","Battery");click("modules","Prediction");const e=app.filteredExamples()[0];check(e.asset_type==="laboratory_cell"&&e.time_basis==="recorded_discharge_cycle"&&e.observed===98.8782576985457,"Battery provenance")});
  test("All filters restore comparisons and samples",()=>{click("components","All");click("modules","All");check(elements.comparisons.children.length===10&&elements["sample-count"].textContent==="1 / 15","Reset comparisons")});
  return results;
}
