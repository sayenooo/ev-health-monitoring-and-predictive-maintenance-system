/* Candidate: direct public Auth/Data API, in-memory JWT only. No secret key. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarCloud=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const known=["battery_v","motor_vibration_rms","inverter_temp_c","coolant_temp_c","charging_kw"];
const states=["review","within_user_limits","unavailable","not_configured"];
function summary(input){
 if(!input||input.field_validated!==false||input.trained_model_inference!==false||!Number.isInteger(input.rows)||input.rows<1||input.rows>10000||!input.channels||typeof input.channels!=="object")throw Error("Invalid HealthCar report");
 const source_kind=input.source==="Illustrative simulated sample — not real EV telemetry"?"illustrative":input.source==="Uploaded CSV — user-provided measurements"?"user_uploaded":null;
 if(!source_kind)throw Error("Unsupported report source.");
 const channels={};
 for(const [k,v] of Object.entries(input.channels)){
  if(!known.includes(k)||!v||!states.includes(v.state))throw Error("Invalid channel.");
  for(const n of ["available","missing","breach_count"])if(!Number.isInteger(v[n])||v[n]<0||v[n]>input.rows)throw Error("Invalid counts.");
  if(v.available+v.missing!==input.rows||v.breach_count>v.available)throw Error("Inconsistent counts.");
  channels[k]={state:v.state,available:v.available,missing:v.missing,breach_count:v.breach_count};
 }
 if(!Object.keys(channels).length)throw Error("No channels.");
 return {source_kind,summary:{rows:input.rows,channels,field_validated:false,trained_model_inference:false}};
}
function create(config,fetcher=globalThis.fetch){
 if(!config||config.enabled!==true||!/^https:\/\/[a-z0-9]{20}\.supabase\.co$/.test(config.url)||!/^sb_publishable_[A-Za-z0-9_-]{10,200}$/.test(config.publishable_key))throw Error("Cloud service not configured.");
 let token=null,expires=0,epoch=0;
 const authenticated=()=>!!token&&Date.now()<expires;
 function reset(){epoch++;token=null;expires=0}
 async function request(path,{method="GET",body,auth=true,prefer}={}){
  if(auth&&!authenticated()){reset();throw Error("Sign in again.")}
  const headers={apikey:config.publishable_key,"Content-Type":"application/json"};
  if(auth)headers.Authorization="Bearer "+token;
  if(prefer)headers.Prefer=prefer;
  const e=epoch;
  const res=await fetcher(config.url+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),cache:"no-store",credentials:"omit",redirect:"error",referrerPolicy:"no-referrer"});
  if(e!==epoch)throw Error("Session changed.");
  if(!res.ok){if(auth&&res.status===401)reset();throw Error(auth?"Cloud request rejected. Sign in again if the session expired.":"Authentication request rejected. Check credentials or email confirmation.")}
  const raw=await res.text();if(e!==epoch)throw Error("Session changed.");return raw?JSON.parse(raw):null;
 }
 const checkId=i=>{if(!uuid.test(i))throw Error("Invalid identifier.");return i};
 return {authenticated,
  async signIn(email,password){reset();const e=epoch;const data=await request("/auth/v1/token?grant_type=password",{method:"POST",auth:false,body:{email,password}});if(e!==epoch||!data||typeof data.access_token!=="string"||!Number.isFinite(data.expires_in)||data.expires_in<=0)throw Error("Invalid session.");token=data.access_token;expires=Date.now()+Math.min(data.expires_in,3600)*1000;return true},
  async signUp(email,password){reset();await request("/auth/v1/signup",{method:"POST",auth:false,body:{email,password}});return true},
  async signOut(){
   // Invalidate the local generation immediately, including in-flight requests.
   const oldToken=authenticated()?token:null;
   reset();
   if(!oldToken)return;
   // Detached logout belongs only to the old session. A delayed response must
   // never reset a newer sign-in or expose results from the old account.
   const res=await fetcher(config.url+"/auth/v1/logout?scope=local",{method:"POST",headers:{apikey:config.publishable_key,"Content-Type":"application/json",Authorization:"Bearer "+oldToken},cache:"no-store",credentials:"omit",redirect:"error",referrerPolicy:"no-referrer"});
   if(!res.ok)throw Error("Remote logout not confirmed. Local session cleared.");
  },
  vehicles:()=>request("/rest/v1/healthcar_vehicles?select=id,alias,model,created_at&order=created_at.desc&limit=100"),
  async addVehicle(alias,model=""){alias=alias.trim();model=model.trim();if(!alias||alias.length>60||model.length>60)throw Error("Invalid vehicle alias.");return request("/rest/v1/healthcar_vehicles",{method:"POST",body:{alias,model},prefer:"return=representation"})},
  removeVehicle:i=>request("/rest/v1/healthcar_vehicles?id=eq."+checkId(i),{method:"DELETE"}),
  reports:i=>request("/rest/v1/healthcar_reports?select=id,source_kind,summary,created_at&vehicle_id=eq."+checkId(i)+"&order=created_at.desc&limit=100"),
  saveReport:(i,r)=>request("/rest/v1/healthcar_reports",{method:"POST",body:{vehicle_id:checkId(i),...summary(r)},prefer:"return=representation"}),
  removeReport:i=>request("/rest/v1/healthcar_reports?id=eq."+checkId(i),{method:"DELETE"})
 };
}
return {create,summary};
});
