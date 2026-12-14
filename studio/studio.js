"use strict";
const byId=id=>document.getElementById(id);
const slots=[{input:"file",preview:"preview",axes:"axesA",status:"status",revision:0,face:null,values:[]},{input:"fileB",preview:"previewB",axes:"axesB",status:"statusB",revision:0,face:null,values:[]}];
function render(){
 for(const slot of slots){
  const node=byId(slot.preview);
  node.textContent=byId("sample").value;
  node.style.fontSize=byId("size").value+"px";
  node.style.fontWeight=byId("weight").value;
  node.dir=byId("dir").value;
  node.style.fontVariationSettings=slot.values.length?slot.values.map(a=>'"'+a.tag+'" '+a.value).join(", "):"normal";
 }
 byId("sizeValue").textContent=byId("size").value+" px";
}
function controls(slot,axes){
 const root=byId(slot.axes);root.replaceChildren();
 slot.values=axes.map(a=>({...a,value:a.def}));
 for(const a of slot.values){
  const label=document.createElement("label"),input=document.createElement("input"),output=document.createElement("output");
  label.textContent=a.tag+" ";input.type="range";input.min=a.min;input.max=a.max;input.step="any";input.value=a.def;
  input.dataset.axis=a.tag;output.textContent=a.def;
  input.oninput=()=>{a.value=Number(input.value);output.textContent=a.value.toFixed(2);render();};
  label.append(input,output);root.append(label);
 }
}
for(const id of ["sample","size","weight","dir"])byId(id).addEventListener("input",render);
for(const [index,slot] of slots.entries()){
 byId(slot.input).addEventListener("change",async()=>{
  const current=++slot.revision,file=byId(slot.input).files[0];
  if(!file)return;
  if(file.size>64*1024*1024){byId(slot.status).textContent="File exceeds 64 MiB";return;}
  try{
   const bytes=await file.arrayBuffer(),axes=readAxes(bytes),w=axes.find(a=>a.tag==="wght");
   const descriptors=w&&w.min>=1&&w.max<=1000&&w.min<w.max?{weight:w.min+" "+w.max}:{};
   const next=new FontFace("CryoLocal"+index+"_"+current,bytes,descriptors);
   await next.load();if(slot.revision!==current)return;
   if(slot.face)document.fonts.delete(slot.face);
   slot.face=next;document.fonts.add(next);
   byId(slot.preview).style.fontFamily=next.family+", sans-serif";
   controls(slot,axes);
   byId(slot.status).textContent=file.name+" loaded locally"+(axes.length?" — "+axes.length+" axes":" — no SFNT axes detected");
   render();
  }catch(e){if(slot.revision===current)byId(slot.status).textContent="Font could not be loaded.";}
 });
}
byId("reset").onclick=()=>{
 for(const slot of slots){
  slot.revision++;if(slot.face)document.fonts.delete(slot.face);slot.face=null;
  byId(slot.input).value="";byId(slot.preview).style.fontFamily="";controls(slot,[]);byId(slot.status).textContent="Reset";
 }
 byId("size").value=48;byId("weight").value=400;byId("dir").value="auto";render();
};
render();
