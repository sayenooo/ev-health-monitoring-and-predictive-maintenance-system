/* Self-contained WebGL renderer for original procedural geometry. No network. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.HealthCarCockpitGPU=api})(typeof globalThis!=="undefined"?globalThis:this,function(){
const W=800,H=450;
function color(hex,shade){return [1,3,5].map(i=>Math.min(1,parseInt(hex.slice(i,i+2),16)/255*shade))}
function faceColor(f,selected){if(!f.key||f.part&&f.key===selected)return f.color;if(f.key!==selected)return "#577f9c";return "#72d2ff"}
function buffers(faces,selected){
 const solid=[],alpha=[];
 for(const f of faces){
  const hex=faceColor(f,selected);
  const dst=f.opacity>=1?solid:alpha;
  for(let i=1;i+1<f.points.length;i++)for(const k of [0,i,i+1]){
   const [x,y]=f.points[k],z=f.depths[k];
   const rgb=color(hex,f.vertexShades?.[k]??f.shade);dst.push(x/W*2-1,1-y/H*2,-z/20,...rgb,f.opacity);
  }
 }
 return {solid:new Float32Array(solid),alpha:new Float32Array(alpha)}
}
function inside(p,poly){
 let result=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const [a,b]=poly[i],[c,d]=poly[j];if((b>p[1])!==(d>p[1])&&p[0]<(c-a)*(p[1]-b)/(d-b)+a)result=!result}return result
}
function pick(faces,x,y){
 for(let i=faces.length-1;i>=0;i--){const f=faces[i];if(f.key&&inside([x,y],f.points))return f.key}
 return null
}
function create(canvas,onLost){
 const gl=canvas.getContext("webgl",{alpha:true,antialias:true,depth:true,premultipliedAlpha:false});
 if(!gl)throw Error("WebGL unavailable");
 function shader(type,src){const sh=gl.createShader(type);if(!sh)throw Error("Shader unavailable");gl.shaderSource(sh,src);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)){gl.deleteShader(sh);throw Error("Shader compile failed")}return sh}
 const vs=shader(gl.VERTEX_SHADER,"attribute vec3 a_position;attribute vec4 a_color;varying vec4 v_color;void main(){gl_Position=vec4(a_position,1.0);v_color=a_color;}");
 const fs=shader(gl.FRAGMENT_SHADER,"precision mediump float;varying vec4 v_color;void main(){gl_FragColor=v_color;}");
 const program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);gl.deleteShader(vs);gl.deleteShader(fs);if(!gl.getProgramParameter(program,gl.LINK_STATUS)){gl.deleteProgram(program);throw Error("Program link failed")}
 const buf=gl.createBuffer(),pos=gl.getAttribLocation(program,"a_position"),col=gl.getAttribLocation(program,"a_color");
 if(!buf||pos<0||col<0)throw Error("GPU buffers unavailable");
 let lost=false;
 canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();lost=true;onLost()});
 function render(faces,selected){
  if(lost||gl.isContextLost())throw Error("WebGL context lost");
  const {solid,alpha}=buffers(faces,selected);
  gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.useProgram(program);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.enableVertexAttribArray(pos);gl.enableVertexAttribArray(col);gl.vertexAttribPointer(pos,3,gl.FLOAT,false,28,0);gl.vertexAttribPointer(col,4,gl.FLOAT,false,28,12);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);
  function draw(v){if(v.length){gl.bufferData(gl.ARRAY_BUFFER,v,gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,v.length/7)}}
  draw(solid);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);draw(alpha);gl.depthMask(true);
  if(gl.getError()!==gl.NO_ERROR)throw Error("WebGL rendering error");
  return (solid.length+alpha.length)/21
 }
 return {render}
}
return {buffers,pick,create,faceColor};
});
