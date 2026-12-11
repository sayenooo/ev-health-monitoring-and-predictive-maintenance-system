/* Original conceptual component meshes, not dimensions or construction of an OEM part. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory();else root.HealthCarComponentGeometry=factory()})(typeof globalThis!=="undefined"?globalThis:this,function(){
const K={battery:"battery_v",motor:"motor_vibration_rms",inverter:"inverter_temp_c",thermal:"coolant_temp_c",charging:"charging_kw"};
const palette={case:"#77818c",dark:"#303943",metal:"#a9b1b8",blue:"#687e92",copper:"#a17e59",ceramic:"#c0c7ca",hose:"#516778"};
const parts=[];
function face(key,part,color,vertices){parts.push({key,part,color,material:"system",vertices})}
function box(key,part,color,x,y,z,a,b,c){
 const v=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([i,j,k])=>[x+i*a/2,y+j*b/2,z+k*c/2]);
 for(const ids of [[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])face(key,part,color,ids.map(i=>v[i]));
}
function cylinder(key,part,color,x,y,z,r,length,axis="y",n=16){
 const ring=s=>Array.from({length:n},(_,i)=>{const a=2*Math.PI*i/n,u=r*Math.cos(a),v=r*Math.sin(a);return axis==="y"?[x+u,y+s*length/2,z+v]:[x+s*length/2,y+u,z+v]});
 const a=ring(-1),b=ring(1);for(let i=0;i<n;i++){const j=(i+1)%n;face(key,part,color,[a[i],a[j],b[j],b[i]])}face(key,part,color,a.slice().reverse());face(key,part,color,b);
}
let k=K.battery;
box(k,"tray",palette.dark,-.15,0,.48,3.75,1.9,.19);
for(const y of [-.93,.93])box(k,"enclosure rail",palette.metal,-.15,y,.65,3.75,.08,.21);
for(const x of [-1.98,1.68])box(k,"enclosure rail",palette.metal,x,0,.65,.09,1.84,.21);
for(let i=0;i<8;i++)for(const y of [-.44,.44]){
 const x=-1.72+i*.45;box(k,"module",palette.blue,x,y,.68,.40,.79,.20);
 box(k,"module cover",palette.case,x,y,.798,.37,.75,.036);
}
for(const y of [-.09,.09])box(k,"illustrative busbar",palette.copper,-.15,y,.83,3.35,.045,.035);
k=K.motor;
cylinder(k,"motor housing",palette.case,2.38,0,.75,.35,.86);
for(const y of [-.39,-.28,-.17,-.06,.05,.16,.27,.38])cylinder(k,"cooling rib",palette.metal,2.38,y,.75,.38,.042);
cylinder(k,"end plate",palette.dark,2.38,-.46,.75,.31,.07);
cylinder(k,"output shaft",palette.metal,2.38,-.57,.75,.10,.16);
box(k,"terminal housing",palette.dark,2.38,.03,1.12,.43,.36,.16);
k=K.inverter;
box(k,"baseplate",palette.metal,1.53,-.65,.95,.69,.70,.10);
box(k,"power module housing",palette.dark,1.53,-.65,1.08,.63,.64,.19);
for(let i=0;i<7;i++)box(k,"heat sink fin",palette.metal,1.26+i*.09,-.65,1.24,.045,.57,.12);
for(const y of [-.83,-.65,-.47])box(k,"terminal",palette.copper,1.89,y,1.10,.13,.10,.09);
k=K.thermal;
for(const z of [.49,1.13])box(k,"radiator header",palette.dark,2.98,0,z,.27,1.64,.11);
for(let i=0;i<13;i++)box(k,"radiator fin",palette.metal,2.98,-.72+i*.12,.81,.22,.04,.59);
for(const y of [-.80,.80])box(k,"side tank",palette.case,2.98,y,.81,.31,.13,.73);
cylinder(k,"coolant port",palette.hose,2.98,-.88,1.08,.065,.17);
cylinder(k,"coolant port",palette.hose,2.98,.88,.56,.065,.17);
k=K.charging;
box(k,"charger enclosure",palette.case,-2.8,.66,.79,.67,.65,.38);
box(k,"cover plate",palette.metal,-2.8,.66,1.006,.63,.61,.055);
for(let i=0;i<6;i++)box(k,"cooling fin",palette.dark,-3.04+i*.095,.66,1.055,.045,.53,.046);
for(const y of [.46,.66,.86])cylinder(k,"connector",palette.dark,-3.16,y,.83,.07,.12,"x",12);
for(const y of [.46,.66,.86])cylinder(k,"connector insert",palette.ceramic,-3.225,y,.83,.038,.025,"x",12);
return {parts,keys:Object.values(K)};
});
