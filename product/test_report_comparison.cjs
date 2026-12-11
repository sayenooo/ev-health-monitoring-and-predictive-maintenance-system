// Saved-report comparison: exact report builder with synthetic fixtures.
const A=require("./reports.js");
function checks(A){
 const up="Uploaded CSV — user-provided measurements",sim="Illustrative simulated sample — not real EV telemetry";
 function channel(unit,values,limits){const a=values.filter(x=>x!==null),latest=values.at(-1),breach=x=>("min" in limits&&x<limits.min)||("max" in limits&&x>limits.max);return {unit,available:a.length,missing:values.length-a.length,latest,min:a.length?Math.min(...a):null,max:a.length?Math.max(...a):null,mean:a.length?a.reduce((s,x)=>s+x,0)/a.length:null,thresholds:limits,breach_count:a.filter(breach).length,state:latest===null?"unavailable":!Object.keys(limits).length?"not_configured":breach(latest)?"review":"within_user_limits",trend:null}}
 function entry(id,source,channels,savedAt){return {id,savedAt,report:{source,rows:4,duration_s:30,field_validated:false,trained_model_inference:false,channels}}}
 const ref=entry("ref",up,{battery_v:channel("V",[100,102,104,106],{max:105}),coolant_temp_c:channel("°C",[20,22,24,null],{max:23}),motor_vibration_rms:channel("m/s²",[1,2,3,4],{max:3}),charging_kw:channel("kW",[0,0,0,0],{})},1000);
 const curr=entry("curr",up,{battery_v:channel("V",[102,null,106,110],{max:105}),coolant_temp_c:channel("°C",[22,24,26,28],{max:25}),inverter_temp_c:channel("°C",[null,null,null,null],{max:50}),charging_kw:channel("kW",[0,0,0,0],{})},2000);
 const sample=entry("sample",sim,curr.report.channels,3000);
 const vehicles=[{id:"v",name:"EV",reports:[ref,curr,sample],tasks:[]},{id:"other",name:"Other",reports:[entry("other-report",up,curr.report.channels,2000)],tasks:[]}];
 const results=[];const check=(n,b)=>{if(!b)throw Error(n);results.push(n)},reject=(fn)=>{try{fn();return false}catch(e){return true}};
 const d=A.compare(vehicles,"v","ref","curr"),get=k=>d.channels.find(x=>x.key===k);
 check("five channel inventory",d.channels.length===5);
 check("latest delta",get("battery_v").latest_delta===4);
 check("mean delta",get("battery_v").mean_delta===3);
 check("completeness delta",get("battery_v").completeness_delta_pp===-25);
 check("identical limits normalize by available",Math.abs(get("battery_v").breach_rate_delta_pp-(200/3-25))<1e-10);
 check("different limits suppress rate",get("coolant_temp_c").breach_rate_delta_pp===null);
 check("missing latest not zero",get("coolant_temp_c").latest_delta===null);
 check("missing channel not zero",get("motor_vibration_rms").current_completeness_pct===null&&get("motor_vibration_rms").mean_delta===null);
 check("all missing channel completeness zero",get("inverter_temp_c").current_completeness_pct===0&&get("inverter_temp_c").current_mean===null);
 check("actual zero retained; no configured rate",get("charging_kw").latest_delta===0&&get("charging_kw").breach_rate_delta_pp===null);
 check("source separation",reject(()=>A.compare(vehicles,"v","sample","curr")));
 check("same report rejected",reject(()=>A.compare(vehicles,"v","curr","curr")));
 check("cross vehicle rejected",reject(()=>A.compare(vehicles,"v","other-report","curr")));
 check("reverse direction",A.compare(vehicles,"v","curr","ref").channels[0].latest_delta===-4);
 check("no field or ML claim",d.field_validated===false&&d.trained_model_inference===false);
 check("no report IDs or notes",!JSON.stringify(d).includes('"report_id"')&&!JSON.stringify(d).includes('"note"'));
 return results;
}
const results=checks(A);
console.log(JSON.stringify({passed:results.length,checks:results,scope:"synthetic local reports; no browser E2E"},null,2));
