const test=require("node:test"),assert=require("node:assert/strict"),GPU=require("./cockpit_webgl.js"),{scene}=require("./cockpit3d.js");
test("triangulates opaque and transparent geometry with finite vertices",()=>{const b=GPU.buffers(scene(),"battery_v");for(const x of [b.solid,b.alpha]){assert.ok(x.length>0);assert.equal(x.length%21,0);assert.ok(x.every(Number.isFinite))}});
test("exterior has only opaque triangles",()=>{const b=GPU.buffers(scene({mode:"exterior"}),"battery_v");assert.ok(b.solid.length>0);assert.equal(b.alpha.length,0)});
test("projected component hit test and no-match",()=>{const s=[{key:"battery_v",points:[[0,0],[10,0],[10,10],[0,10]]},{key:"coolant_temp_c",points:[[2,2],[8,2],[8,8],[2,8]]}];assert.equal(GPU.pick(s,5,5),"coolant_temp_c");assert.equal(GPU.pick(s,1,1),"battery_v");assert.equal(GPU.pick(s,20,20),null)});
test("missing WebGL fails explicitly",()=>{assert.throws(()=>GPU.create({getContext:()=>null},()=>{}),/WebGL unavailable/)});

test("nonselected component uses neutral technical palette",()=>{assert.equal(GPU.faceColor({key:"coolant_temp_c",part:"fin",color:"#ffffff"},"battery_v"),"#697582");assert.equal(GPU.faceColor({key:"battery_v",part:"module",color:"#687e92"},"battery_v"),"#687e92");assert.equal(GPU.faceColor({key:null,color:"#a2abb4"},"battery_v"),"#a2abb4")});
