// Scope: exact inline component renderer, mock DOM; not browser E2E.
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"cockpit.html"),"utf8");
const start=html.indexOf("function componentResearchDraw(){"),end=html.indexOf("\nfunction overviewDraw(){",start);
if(start<0||end<0||!html.includes("function overviewDraw(){componentResearchDraw();"))throw Error("Missing renderer or integration hook");
const research={"battery_v":["battery","Battery scope"],"motor_vibration_rms":["motor","Motor scope"],"inverter_temp_c":["inverter","Inverter scope"],"coolant_temp_c":["thermal","Thermal scope"],"charging_kw":["charging","Charging scope"]};
const api={components:Object.fromEntries(Object.entries(research).map(([k,[id]])=>[k,{name:id}]))};
const elements=new Map(),$=id=>{if(!elements.has(id))elements.set(id,{dataset:{},textContent:"",hidden:false,href:""});return elements.get(id)};
const ctx=vm.createContext({research,api,$,selected:null,overviewCatalog:null});
vm.runInContext(html.slice(start,end),ctx);
function runChecks(draw,set,el){
 const p={status:"recorded_local_parity",server_inference_verified:false,field_validated:false,rows:7629,max_abs_delta:7.1e-15};
 const thermal={id:"thermal",status:"archive_only",field_validated:false,task:"Thermal",local_verification:p};
 const charging={id:"charging",status:"archive_only",field_validated:false,task:"Charging",local_verification:{...p,rows:155841}};
 const battery={id:"battery",status:"historical_inference",field_validated:false,task:"Battery"};
 const motor={id:"motor",status:"historical_inference",field_validated:false,task:"Motor"};
 const inverter={id:"inverter",status:"unavailable",field_validated:false,task:"Inverter"};
 const catalog={field_validated:false,components:[battery,motor,inverter,thermal,charging]};
 let results=[];
 const check=(name,condition)=>{if(!condition)throw Error(name);results.push(name)};
 const show=(key,c)=>{set(key,c);draw()};
 const st=()=>el("component-research-status").textContent;
 const proof=()=>el("component-research-proof");
 show("coolant_temp_c",catalog);check("thermal local evidence",st()==="Archive only"&&!proof().hidden&&proof().textContent.includes("archived rows"));
 show("charging_kw",catalog);check("charging selection",!proof().hidden&&proof().textContent.includes((155841).toLocaleString())&&el("component-research-open").href==="/ml#charging-research");
 show("battery_v",catalog);check("battery clears previous evidence",st()==="Historical inference"&&proof().hidden&&proof().textContent==="");
 show("motor_vibration_rms",catalog);check("motor link",el("component-research-open").href==="/ml#motor-research");
 show("inverter_temp_c",catalog);check("unavailable model",st()==="Unavailable"&&proof().hidden);
 show("coolant_temp_c",null);check("missing catalog",st()==="Status not checked"&&proof().hidden);
 show("coolant_temp_c",{...catalog,components:[thermal,thermal]});check("duplicate record rejected",st()==="Status not checked");
 show("coolant_temp_c",{...catalog,components:[{...thermal,local_verification:{...p,server_inference_verified:true}}]});check("invalid proof rejected",st()==="Archive only"&&proof().hidden);
 show("coolant_temp_c",{...catalog,field_validated:true});check("invalid field claim rejected",st()==="Status not checked");
 return results;
}
const results=runChecks(ctx.componentResearchDraw,(key,c)=>{ctx.selected=key;ctx.overviewCatalog=c},$);
console.log(JSON.stringify({passed:results.length,checks:results,scope:"mock DOM; not browser E2E"},null,2));
