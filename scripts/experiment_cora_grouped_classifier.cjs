// Fixed exploratory logistic regression, no dependencies beyond Node.js.
const fs=require("node:fs");
const crypto=require("node:crypto");
function experiment(prior,other){
  const feats=["centered_rms","pearson_kurtosis","crest_factor"], speeds=[5,15,50,60];
  const map=new Map(), hashes=new Set();
  for(const row of [...prior.signals.map(x=>({...x,setpoint:50})),...other.signals]){
    if(hashes.has(row.sha256))throw Error("duplicate waveform");
    hashes.add(row.sha256);
    if(!speeds.includes(row.setpoint)||!["H","BD"].includes(row.state)||![1,2,3,4,5].includes(row.repeat)||!["Vx","C1"].includes(row.channel))throw Error("invalid identity");
    const key=[row.setpoint,row.state,row.repeat].join("/");
    const v=map.get(key)||{key,speed:row.setpoint,label:Number(row.state==="BD"),repeat:row.repeat};
    if(v[row.channel])throw Error("duplicate channel");
    v[row.channel]=feats.map(f=>row.features[f]);
    if(!v[row.channel].every(Number.isFinite))throw Error("nonfinite input");
    map.set(key,v);
  }
  const full=[...map.values()].sort((a,b)=>a.key.localeCompare(b.key,"en"));
  const missing=full.filter(x=>!x.C1||!x.Vx);
  if(hashes.size!==79||full.length!==40||missing.length!==1||missing[0].key!=="60/H/1"||!missing[0].Vx)throw Error("unexpected cohort");
  const models={
    majority:null,
    crest:x=>[x.Vx[2]],
    vibration:x=>x.Vx,
    fusion:x=>[...x.Vx,...x.C1],
    fusion_frequency:x=>[...x.Vx,...x.C1,x.speed],
    fusion_frequency_interactions:x=>[...x.Vx,...x.C1,x.speed,...[...x.Vx,...x.C1].map(v=>v*x.speed)]
  };
  const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
  const sigmoid=z=>1/(1+Math.exp(-Math.max(-40,Math.min(40,z))));
  function fit(train,fn){
    if(!fn){const p=mean(train.map(x=>x.label));return ()=>p;}
    const x=train.map(fn), y=train.map(z=>z.label);
    const m=x[0].map((_,i)=>mean(x.map(row=>row[i])));
    const sd=m.map((v,i)=>Math.sqrt(mean(x.map(row=>(row[i]-v)**2)))||1);
    const standard=row=>row.map((v,i)=>(v-m[i])/sd[i]);
    const z=x.map(standard);
    let w=m.map(()=>0), bias=0;
    for(let t=0;t<2000;t++){
      const e=z.map((row,i)=>sigmoid(bias+row.reduce((s,v,j)=>s+v*w[j],0))-y[i]);
      const grad=w.map((v,j)=>mean(z.map((row,i)=>e[i]*row[j]))+0.1*v);
      w=w.map((v,j)=>v-0.1*grad[j]);bias-=0.1*mean(e);
    }
    return row=>sigmoid(bias+standard(fn(row)).reduce((s,v,j)=>s+v*w[j],0));
  }
  function metrics(rows){
    const tp=rows.filter(x=>x.label===1&&x.pred===1).length,tn=rows.filter(x=>x.label===0&&x.pred===0).length,fp=rows.filter(x=>x.label===0&&x.pred===1).length,fn=rows.filter(x=>x.label===1&&x.pred===0).length;
    const p=rows.filter(x=>x.label===1),n=rows.filter(x=>x.label===0);
    return {tp,tn,fp,fn,macro_f1:(2*tp/(2*tp+fp+fn)+2*tn/(2*tn+fp+fn))/2,balanced_accuracy:(tp/(tp+fn)+tn/(tn+fp))/2,auc:mean(p.flatMap(a=>n.map(b=>Number(a.score>b.score)+0.5*Number(a.score===b.score))))};
  }
  const output={scope:"exploratory same-bench leave-one-frequency-setpoint-out",source_waveforms:hashes.size,full_repeat_records:full.length,missing_key:missing[0].key,independent_ev_validation:false,model_promoted:false,cohorts:{}};
  for(const [cohort,rows,names] of [["complete_case",full.filter(x=>x.C1&&x.Vx),Object.keys(models)],["vibration_all",full,["majority","crest","vibration"]]]){
    const results={};
    for(const name of names){
      const folds=speeds.map(speed=>{
        const train=rows.filter(x=>x.speed!==speed),test=rows.filter(x=>x.speed===speed);
        if(train.some(x=>x.speed===speed)||train.length+test.length!==rows.length)throw Error("split contamination");
        const score=fit(train,models[name]);
        const predictions=test.map(x=>{const p=score(x);return {key:x.key,label:x.label,score:p,pred:Number(p>0.5)}});
        return {test_setpoint:speed,train_count:train.length,test_count:test.length,train_setpoints:speeds.filter(s=>s!==speed),metrics:metrics(predictions),predictions};
      });
      results[name]={folds,mean_fold_macro_f1:mean(folds.map(x=>x.metrics.macro_f1)),mean_fold_balanced_accuracy:mean(folds.map(x=>x.metrics.balanced_accuracy)),mean_fold_auc:mean(folds.map(x=>x.metrics.auc))};
    }
    output.cohorts[cohort]={n:rows.length,models:results};
  }
  return output;
}
const paths=["reports/p05_cora_repeat_features_20261211.json","reports/p05_cora_speed_robustness_20261211.json"];
const bytes=paths.map(p=>fs.readFileSync(p));
const result=experiment(...bytes.map(b=>JSON.parse(b.toString("utf8"))));
result.input_sha256=Object.fromEntries(paths.map((p,i)=>[p,crypto.createHash("sha256").update(bytes[i]).digest("hex")]));
console.log(JSON.stringify(result));
