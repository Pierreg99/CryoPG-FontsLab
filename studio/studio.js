"use strict";
const byId=id=>document.getElementById(id);
const slots=[{file:"file",preview:"preview",axes:"axesA",status:"status",face:null,revision:0,values:{}},{file:"fileB",preview:"previewB",axes:"axesB",status:"statusB",face:null,revision:0,values:{}}];
function render(){
 for(const slot of slots){
  const node=byId(slot.preview);
  node.textContent=byId("sample").value;
  node.style.fontSize=byId("size").value+"px";
  node.style.fontWeight=slot.values.wght===undefined?byId("weight").value:slot.values.wght;
  node.style.fontVariationSettings=Object.entries(slot.values).map(([tag,value])=>'"'+tag+'" '+value).join(", ")||"normal";
  node.dir=byId("dir").value;
 }
 byId("sizeValue").textContent=byId("size").value+" px";
}
for(const id of ["sample","size","weight","dir"])byId(id).addEventListener("input",render);
function axisControls(slot,axes){
 const root=byId(slot.axes);root.replaceChildren();slot.values={};
 for(const a of axes){
  slot.values[a.tag]=a.def;
  const label=document.createElement("label"),slider=document.createElement("input"),out=document.createElement("output");
  label.textContent=a.tag+" ";slider.type="range";slider.min=a.min;slider.max=a.max;slider.step="any";slider.value=a.def;
  slider.dataset.axis=a.tag;slider.disabled=a.min===a.max;slider.setAttribute("aria-label",a.tag+" axis "+slot.preview);
  out.textContent=String(a.def);slider.oninput=()=>{slot.values[a.tag]=Number(slider.value);out.textContent=slider.value;render();};
  label.append(slider,out);root.append(label);
 }
}
for(const slot of slots)byId(slot.file).addEventListener("change",async()=>{
 const current=++slot.revision,file=byId(slot.file).files[0];if(!file)return;
 if(file.size>64*1024*1024){byId(slot.status).textContent="File exceeds 64 MiB";return;}
 try{
  const bytes=await file.arrayBuffer(),axes=readAxes(bytes),w=axes.find(a=>a.tag==="wght");
  const descriptors=w&&w.min>=1&&w.max<=1000&&w.min<w.max?{weight:w.min+" "+w.max}:{};
  const next=new FontFace("CryoLocal"+slot.preview+current,bytes,descriptors);
  await next.load();if(slot.revision!==current)return;
  if(slot.face)document.fonts.delete(slot.face);
  slot.face=next;document.fonts.add(next);byId(slot.preview).style.fontFamily=next.family+", sans-serif";
  axisControls(slot,axes);byId(slot.status).textContent=file.name+" loaded locally; "+axes.length+" SFNT axes";render();
 }catch(e){if(slot.revision===current)byId(slot.status).textContent="Font could not be loaded: "+e.message;}
});
byId("reset").onclick=()=>{
 for(const slot of slots){slot.revision++;if(slot.face)document.fonts.delete(slot.face);slot.face=null;byId(slot.file).value="";byId(slot.preview).style.fontFamily="";axisControls(slot,[]);byId(slot.status).textContent="Reset";}
 byId("size").value=48;byId("weight").value=400;byId("dir").value="auto";render();
};
render();
