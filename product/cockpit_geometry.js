/* Original stylized EV fastback: procedural body, glass, trim and detailed wheels. No OEM asset. */
(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory();else root.HealthCarGeometry=factory()})(typeof globalThis!=="undefined"?globalThis:this,function(){
const face=(vertices,color,material)=>({vertices,color,material,key:null});
const wheelX=[-2.42,2.42],TAU=2*Math.PI;
function sample(anchors,step=.13){
 const out=[];for(let i=0;i<anchors.length-1;i++){
  const a=anchors[i],b=anchors[i+1],p=anchors[Math.max(0,i-1)],q=anchors[Math.min(anchors.length-1,i+2)],n=Math.ceil((b[0]-a[0])/step);
  for(let j=0;j<n;j++){const t=j/n,t2=t*t,t3=t2*t;out.push([a[0]+(b[0]-a[0])*t,...a.slice(1).map((v,k)=>{const z=k+1;return .5*((2*v)+(-p[z]+b[z])*t+(2*p[z]-5*v+4*b[z]-q[z])*t2+(-p[z]+3*v-3*b[z]+q[z])*t3)})])}
 }out.push(anchors.at(-1));return out;
}
function arch(x,low,high){const d=Math.min(...wheelX.map(w=>Math.abs(x-w)));if(d>=.65)return low;return Math.min(high-.06,Math.max(low,.53+Math.sqrt(.65*.65-d*d)))}
function loft(anchors,material){
 const glass=material==="glass",rings=sample(anchors).map(([x,w,low,high])=>{
  const edge=glass?low:arch(x,low,high),span=high-edge;
  return [[x,-w*.53,low],[x,-w*.89,edge],[x,-w,edge+span*.22],[x,-w*.96,edge+span*.63],[x,-w*.81,high-.045],[x,-w*.42,high-.012],[x,0,high],[x,w*.42,high-.012],[x,w*.81,high-.045],[x,w*.96,edge+span*.63],[x,w,edge+span*.22],[x,w*.89,edge],[x,w*.53,low],[x,0,low]]
 });
 const faces=[];for(let i=0;i<rings.length-1;i++)for(let j=0;j<14;j++){const k=(j+1)%14;const c=glass?(j>=4&&j<=8?"#20374c":"#3a546b"):(j===0||j===12||j===13?"#60778a":"#b8c9d8");faces.push(face([rings[i][j],rings[i+1][j],rings[i+1][k],rings[i][k]],c,material))}
 // End caps triangulated around their interior centroid; no concave fan from boundary vertex.
 for(const ring of [rings[0],rings.at(-1)]){const center=ring[0].map((_,i)=>ring.reduce((s,p)=>s+p[i],0)/ring.length);for(let i=0;i<ring.length;i++)faces.push(face([center,ring[i],ring[(i+1)%ring.length]],glass?"#304a63":"#a9bdce",material))}
 return faces;
}
function wheel(x,y){
 const out=[],z=.53,N=32,s=y<0?-1:1;
 const ring=(r,d)=>Array.from({length:N},(_,i)=>[x+Math.cos(TAU*i/N)*r,y+d*s,z+Math.sin(TAU*i/N)*r]);
 const tires=[ring(.43,-.23),ring(.515,-.19),ring(.55,-.10),ring(.55,.10),ring(.515,.19),ring(.43,.23)];
 function band(a,b,c,m){for(let i=0;i<N;i++){const j=(i+1)%N;out.push(face([a[i],a[j],b[j],b[i]],c,m))}}
 for(let j=0;j<tires.length-1;j++)band(tires[j],tires[j+1],j===2?"#202b36":"#283541","tire");
 const rim=ring(.425,.233),inner=ring(.35,.235);band(tires.at(-1),rim,"#53677b","rim");band(rim,inner,"#b2c5d6","rim");
 const disc=ring(.31,.216);for(let i=0;i<N;i++)out.push(face([[x,y+.216*s,z],disc[i],disc[(i+1)%N]],"#394d60","brake"));
 const hub=ring(.105,.248);for(let i=0;i<N;i++)out.push(face([[x,y+.248*s,z],hub[i],hub[(i+1)%N]],"#8ba0b4","rim"));
 for(let i=0;i<10;i++){const a=TAU*i/10,b=a+.09;const p=(r,t,d)=>[x+r*Math.cos(t),y+d*s,z+r*Math.sin(t)];out.push(face([p(.095,a-.18,.245),p(.35,b-.055,.237),p(.35,b+.055,.237),p(.095,a+.18,.245)],"#c8d6e3","spoke"))}
 return out;
}
const shell=loft([[-3.48,.55,.53,.93],[-3.30,.95,.43,1.04],[-3.02,1.21,.37,1.18],[-2.50,1.38,.35,1.32],[-1.78,1.38,.34,1.39],[-.5,1.37,.34,1.38],[1.1,1.36,.34,1.34],[2.42,1.35,.35,1.24],[3.05,1.15,.42,1.12],[3.48,.61,.53,.94]],"body");
const cabin=loft([[-1.98,.75,1.34,1.40],[-1.47,.96,1.35,1.76],[-.88,1.01,1.36,2.04],[-.18,1.02,1.36,2.13],[.55,1.0,1.35,2.10],[1.10,.94,1.32,1.91],[1.75,.79,1.28,1.49],[2.02,.60,1.25,1.32]],"glass");
const details=[];for(const side of [-1,1]){
 const y=side*1.371;for(const x of [-.94,.68])details.push(face([[x,y,1.15],[x+.28,y,1.15],[x+.28,y,1.19],[x,y,1.19]],"#425c71","trim"));
 for(const [x,c] of [[-3.15,"#def4ff"],[3.15,"#e96271"]])details.push(face([[x,side*.82,1.12],[x,side*1.06,1.10],[x+Math.sign(x)*.055,side*.96,1.17],[x+Math.sign(x)*.055,side*.78,1.19]],c,"light"));
}
const wheels=wheelX.flatMap(x=>[-1.42,1.42].flatMap(y=>wheel(x,y)));
return {shell,cabin,details,wheels,sample,arch};
});
