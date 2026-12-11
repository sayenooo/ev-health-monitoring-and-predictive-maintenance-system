/* Source-separated cockpit overview. No aggregate health or safety score. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory(require("./predictive.js"));else root.HealthCarOverview=factory(root.HealthCarPredictive)})(typeof globalThis!=="undefined"?globalThis:this,function(P){
const keys=Object.keys(P.ids);
function build({report=null,preview=false,live=null,history=null,catalog=null}={}){
 const mode=live?"live":history?"history":report?preview?"preview":"report":"empty";
 const valid=report?.schema==="healthcar.vehicle_measurement_report.v1"&&report.field_validated===false&&report.trained_model_inference===false&&Array.isArray(report.channels);
 const useReport=valid&&["report","preview"].includes(mode);
 const components=keys.map(k=>{
  const c=useReport?report.channels.find(c=>c.key===k):null,item=P.catalogItem(catalog,k);
  const latest=mode==="live"?(live.fresh&&Number.isFinite(live.values?.[k])?live.values[k]:null):mode==="history"?(Number.isFinite(history.values?.[k])?history.values[k]:null):Number.isFinite(c?.latest)?c.latest:null;
  return {key:k,latest,state:mode==="history"?history.states[k]:mode==="live"?(latest===null?"missing":"received"):c?.state||"not_recorded",local_trend:useReport&&!!P.local(c),research_status:item?.status||"unknown"};
 });
 const counts={available:components.filter(c=>c.latest!==null).length,deviations:useReport?report.summary.limit_breach_measurements:mode==="history"?components.filter(c=>c.state==="review").length:null,linked_open_tasks:useReport&&!preview?report.summary.linked_open_tasks:null,local_trends:useReport?components.filter(c=>c.local_trend).length:null};
 const research={historical:components.filter(c=>c.research_status==="historical_inference").length,archive:components.filter(c=>c.research_status==="archive_only").length,unavailable:components.filter(c=>c.research_status==="unavailable").length,unknown:components.filter(c=>c.research_status==="unknown").length};
 return {mode,source:mode==="live"?live.source:mode==="history"?history.source:useReport?report.source:null,counts,components,research,field_validated:false,qualification:"Separate measurement availability, user-limit deviations and research readiness; no health score, diagnosis or safety clearance."};
}
return {build};
});
