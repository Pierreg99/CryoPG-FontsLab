"use strict";
const byId=id=>document.getElementById(id);
const slots={A:{face:null,rev:0,axes:[],values:{}},B:{face:null,rev:0,axes:[],values:{}}};
function render(){
 for(const key of ["A","B"]){const p=byId(key==="A"?"preview":"previewB"),s=slots[key];
  p.textContent=byId("sample").value;p.style.fontSize=byId("size").value+"px";p.style.fontWeight=byId("weight").value;p.dir=byId("dir").value;
  p.style.fontFamily=s.face?s.face.family+", sans-serif":"";
  p.style.fontVariationSettings=s.axes.length?s.axes.map(a=>'"'+a.tag+'" '+s.values[a.tag]).join(", "):"normal";
 }
 byId("sizeValue").textContent=byId("size").value+" px";
}
function axisControls(key){
 const s=slots[key],root=byId("axes"+key);root.replaceChildren();
 for(const a of s.axes){const label=document.createElement("label"),range=document.createElement("input"),out=document.createElement("output");
  label.textContent=a.tag+" ";range.type="range";range.min=a.min;range.max=a.max;range.step="any";range.value=s.values[a.tag];range.dataset.axis=a.tag;
  range.setAttribute("aria-label",key+" "+a.tag);out.textContent=range.value;
  range.oninput=()=>{s.values[a.tag]=Number(range.value);out.textContent=range.value;render();};label.append(range,out);root.append(label);
 }
}
for(const id of ["sample","size","weight","dir"])byId(id).addEventListener("input",render);
for(const key of ["A","B"]){const s=slots[key],input=byId(key==="A"?"file":"fileB");
 input.addEventListener("change",async()=>{
  const rev=++s.rev,file=input.files[0];if(!file)return;
  const status=byId("status"+(key==="A"?"":"B"));
  if(file.size>64*1024*1024){status.textContent="File exceeds 64 MiB";return;}
  try{
   const bytes=await file.arrayBuffer(),axes=readFontAxes(bytes),weight=axes?.find(a=>a.tag==="wght");
   const next=new FontFace("CryoLocal"+key+rev,bytes,weight&&weight.min>=1&&weight.max<=1000&&weight.min<weight.max?{weight:weight.min+" "+weight.max}:{});
   await next.load();if(rev!==s.rev)return;
   if(s.face)document.fonts.delete(s.face);s.face=next;document.fonts.add(next);
   s.axes=axes||[];s.values=Object.fromEntries(s.axes.map(a=>[a.tag,a.default]));axisControls(key);render();
   status.textContent=file.name+" loaded locally"+(axes===null?"; automatic axes require TTF/OTF":axes.length?"; "+axes.length+" variable axes":"; static font");
  }catch(e){if(rev===s.rev)status.textContent="Font could not be loaded: "+e.message;}
 });
}
byId("reset").addEventListener("click",()=>{
 for(const key of ["A","B"]){const s=slots[key];s.rev++;if(s.face)document.fonts.delete(s.face);s.face=null;s.axes=[];s.values={};byId(key==="A"?"file":"fileB").value="";byId("status"+(key==="A"?"":"B")).textContent="Reset";axisControls(key);}
 byId("size").value=48;byId("weight").value=400;byId("dir").value="auto";render();
});
render();
