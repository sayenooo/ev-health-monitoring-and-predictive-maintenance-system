/* Conceptual topology only. Links are not measured flows, OEM wiring or routing. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory();else root.HealthCarTechnicalMap=factory()})(typeof globalThis!=="undefined"?globalThis:this,function(){
const inventory=[
 {key:"battery_v",label:"Battery",unit:"V",x:300,y:155},
 {key:"motor_vibration_rms",label:"Motor",unit:"m/s²",x:520,y:155},
 {key:"inverter_temp_c",label:"Inverter",unit:"°C",x:410,y:62},
 {key:"coolant_temp_c",label:"Thermal",unit:"°C",x:300,y:260},
 {key:"charging_kw",label:"Charging",unit:"kW",x:80,y:155}];
const links={electrical:[
 ["charging_kw","battery_v"],["battery_v","inverter_temp_c"],["inverter_temp_c","motor_vibration_rms"]],thermal:[
 ["coolant_temp_c","battery_v"],["coolant_temp_c","motor_vibration_rms"],["coolant_temp_c","inverter_temp_c"],["coolant_temp_c","charging_kw"]]};
function build(type,report=null,live=null,history=null){
 if(!Object.hasOwn(links,type))throw Error("Unknown schematic");
 const valid=report?.schema==="healthcar.vehicle_measurement_report.v1"&&report.field_validated===false&&report.trained_model_inference===false&&["Illustrative simulated sample — not real EV telemetry","Uploaded CSV — user-provided measurements"].includes(report.source)&&Array.isArray(report.channels);
 const nodes=inventory.map(n=>{
  if(history){const latest=Number.isFinite(history.values?.[n.key])?history.values[n.key]:null;return {...n,latest,state:history.states[n.key]}}
  if(live){const latest=live.fresh&&Number.isFinite(live.values?.[n.key])?live.values[n.key]:null;return {...n,latest,state:latest===null?"missing":"unconfigured"}}
  const c=valid?report.channels.find(c=>c.key===n.key):null;
  const latest=c?.unit===n.unit&&Number.isFinite(c.latest)?c.latest:null;
  const state=c?.breaches>0?"review":latest===null?"missing":c.state==="not_configured"?"unconfigured":"within_limits";
  return {...n,latest,state};
 });
 return {type,nodes,links:links[type].map(([a,b])=>({a,b})),source:history?history.source:live?live.source:valid?report.source:null,field_validated:false,qualification:"Illustrative system relationships only; not OEM wiring, measured flow, direction, current or coolant rate. Labels show independent report channel values, not link measurements."};
}
return {build};
});
