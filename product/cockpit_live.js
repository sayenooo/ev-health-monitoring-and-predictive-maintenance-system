/* Temporary stream reader. Credentials in closure only; no local storage. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory();else root.HealthCarCockpitLive=factory()})(typeof globalThis!=="undefined"?globalThis:this,function(){
const keys=["battery_v","motor_vibration_rms","inverter_temp_c","coolant_temp_c","charging_kw"],kinds=["illustrative","external_unverified"],finite=Number.isFinite;
const label=k=>k==="illustrative"?"Illustrative generated stream — not real telemetry":"External sender — source and physical vehicle unverified";
function validate(d){
 if(!d||!kinds.includes(d.kind)||d.field_validated!==false||d.trained_model_inference!==false||!finite(d.expires_at)||!Array.isArray(d.samples)||d.samples.length>600||!(d.last_received_age_s===null||finite(d.last_received_age_s)&&d.last_received_age_s>=0))throw Error("Invalid stream response");
 let prev=-1;const samples=d.samples.map((s,i)=>{
  if(s.seq!==i+1||!finite(s.t_s)||s.t_s<=prev||s.t_s<0||!s.values||Array.isArray(s.values)||typeof s.values!=="object"||!Object.keys(s.values).length||Object.keys(s.values).some(k=>!keys.includes(k)||!(s.values[k]===null||finite(s.values[k]))))throw Error("Invalid stream sample");
  prev=s.t_s;return {t_s:s.t_s,values:Object.fromEntries(keys.map(k=>[k,s.values[k]??null]))};
 });
 if((samples.length===0)!==(d.last_received_age_s===null))throw Error("Invalid stream age");
 return {kind:d.kind,expires_at:d.expires_at,samples,age:d.last_received_age_s};
}
function view(d,elapsed=0,failed=false){
 const age=d?.age==null?null:d.age+Math.max(0,elapsed),fresh=!failed&&age!==null&&age<=10;
 const values=Object.fromEntries(keys.map(k=>[k,fresh?d.samples.at(-1)?.values[k]??null:null]));
 return {source:d?label(d.kind):"Temporary stream — awaiting data",fresh,age,count:d?.samples.length||0,values,series:Object.fromEntries(keys.map(k=>[k,fresh?d.samples.slice(-120).map(s=>[s.t_s,s.values[k]]):[]])),field_validated:false};
}
function mount(onUpdate,onEnded){
 let s=null,active=false,owned=false,epoch=0,poll=null,sendTimer=null,tick=null,received=null,receivedAt=0,lastState="",failure="",polling=false,sending=false,i=0,stopping=false;
 async function req(path,method="GET",key=null,payload){
  const headers={};if(key)headers.Authorization="Bearer "+key;if(payload!==undefined)headers["Content-Type"]="application/json";
  const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),8000);
  try{const r=await fetch(path,{method,headers,body:payload===undefined?undefined:JSON.stringify(payload),cache:"no-store",signal:ctrl.signal});if(!r.ok){const e=Error("Stream request failed (HTTP "+r.status+")");e.status=r.status;throw e}return await r.json()}finally{clearTimeout(timer)}
 }
 const path=()=>"/api/live/sessions/"+s.session_id;
 function halt(){clearInterval(poll);clearInterval(sendTimer);clearInterval(tick);poll=sendTimer=tick=null}
 function publish(force=false){if(!active)return;const d=view(received,(performance.now()-receivedAt)/1000,!!failure||stopping),status=stopping?"Ending session…":failure||(!s?"Connecting…":d.fresh?"Receiving measurements":d.age===null?"Waiting for first sample":"Stream stale — latest values hidden");const state=status+"|"+d.count+"|"+d.fresh+"|"+(d.age===null?"none":Math.floor(d.age));if(force||state!==lastState){lastState=state;onUpdate(d,status,!!s&&!stopping,owned)}}
 function fail(message){failure=message;halt();publish(true)}
 async function refresh(){if(!active||!s||polling||stopping||failure)return;polling=true;const e=epoch,started=performance.now(),session=s;try{const d=validate(await req(path()+"/samples","GET",session.read_key));if(e!==epoch)return;if(session.kind&&d.kind!==session.kind)throw Error("Stream source mismatch");received=d;receivedAt=started;publish(true)}catch(err){if(e===epoch)fail("Polling stopped; latest values hidden. End session or detach.")}finally{if(e===epoch)polling=false}}
 async function send(){if(!active||!s||!owned||sending||stopping||failure)return;sending=true;const e=epoch,t=i++,session=s;try{await req(path()+"/samples","POST",session.write_key,{t_s:t,values:{battery_v:372-t*.015+Math.sin(t/5),motor_vibration_rms:1.4+Math.sin(t/8)*.2,inverter_temp_c:42+t*.04,coolant_temp_c:29+t*.03,charging_kw:30+Math.sin(t/8)*3}});if(e===epoch&&i>=600){clearInterval(sendTimer);sendTimer=null}}catch(err){if(e===epoch)fail("Illustrative sender stopped; latest values hidden. End session.")}finally{if(e===epoch)sending=false}}
 function begin(){if(active)return false;epoch++;active=true;owned=false;s=null;received=null;receivedAt=performance.now();failure="";stopping=false;polling=sending=false;i=0;lastState="";publish(true);return true}
 function timers(){poll=setInterval(refresh,2000);tick=setInterval(()=>publish(),250);if(owned){sendTimer=setInterval(send,1000);send()}refresh()}
 function ended(message){halt();epoch++;active=owned=stopping=false;s=null;received=null;failure="";onEnded(message)}
 async function start(){if(!begin())return;const e=epoch;try{const d=await req("/api/live/sessions","POST",null,{kind:"illustrative"});if(e!==epoch)return;if(!/^[a-f0-9]{32}$/.test(d.session_id)||!/^[-_A-Za-z0-9]{43}$/.test(d.read_key)||!/^[-_A-Za-z0-9]{43}$/.test(d.write_key)||d.kind!=="illustrative")throw Error("Invalid session");s=d;owned=true;timers()}catch(err){if(e===epoch)ended("Session creation not confirmed. Any unconfirmed temporary session expires automatically.")}}
 function attach(id,key){if(!/^[a-f0-9]{32}$/.test(id)||!/^[-_A-Za-z0-9]{43}$/.test(key))throw Error("Enter a valid session ID and read key.");if(!begin())return;s={session_id:id,read_key:key};timers()}
 async function stop(){if(!active||!s||stopping)return;halt();epoch++;stopping=true;publish(true);if(!owned){ended("Detached; the sender session was not deleted.");return}try{const d=await req(path(),"DELETE",s.write_key);if(d.deleted!==true)throw Error("Deletion not confirmed");ended("Session deleted.")}catch(err){stopping=false;failure="Deletion not confirmed. Retry ending the session or allow expiry.";publish(true)}}
 return {start,attach,stop,active:()=>active};
}
return {validate,view,mount};
});
