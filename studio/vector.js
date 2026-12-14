"use strict";
const el=id=>document.getElementById(id);
const arity={M:2,L:2,Q:4,C:6,Z:0};
const records=new Map();
let pairs=[], drag=null, importRevision=0;
const undoStack=[],redoStack=[];
let last=null;
const HISTORY_BYTES=12*1024*1024;
function snapshot(){
 return JSON.stringify({family:el("family").value,code:el("code").value,advance:el("advance").value,commands:read(),glyphs:[...records.values()],pairs,selected:el("glyphs").value});
}
function trim(stack){while(stack.length>30||stack.reduce((sum,x)=>sum+x.length*2,0)>HISTORY_BYTES)stack.shift();}
function checkpoint(){
 const next=snapshot();if(next===last)return;
 if(last!==null){undoStack.push(last);trim(undoStack);}
 last=next;redoStack.length=0;
}
function restoreSnapshot(raw){
 const p=JSON.parse(raw);
 records.clear();for(const g of p.glyphs)records.set(g.codepoint,g);
 pairs=p.pairs;el("family").value=p.family;el("code").value=p.code;el("advance").value=p.advance;
 sync();el("glyphs").value=p.selected;update(p.commands,false);last=snapshot();
}
function travel(from,to){
 if(!from.length)throw Error("No project history");
 to.push(snapshot());trim(to);restoreSnapshot(from.pop());
}
const integer=(v,min,max)=>Number.isInteger(v)&&v>=min&&v<=max;
const scalar=v=>integer(v,32,0x10ffff)&&!(v>=0xd800&&v<=0xdfff);
const familyOK=v=>typeof v==="string"&&/^[A-Za-z0-9 -]{1,48}$/.test(v)&&/[A-Za-z0-9]/.test(v);
function validate(cmds,closed=false){
 if(!Array.isArray(cmds)||cmds.length>1024)throw Error("Invalid command count");
 let open=false,segments=0;
 for(const c of cmds){
  if(!Array.isArray(c)||!Object.hasOwn(arity,c[0])||c.length!==arity[c[0]]+1||!c.slice(1).every(v=>integer(v,-2048,2048)))throw Error("Invalid command");
  if(c[0]==="M"){if(open)throw Error("Close contour first");open=true;segments=0;}
  else if(!open)throw Error("Start with M");
  else if(c[0]==="Z"){if(segments<2)throw Error("Need two segments");open=false;}
  else segments++;
 }
 if(closed&&open)throw Error("Close contours first");
 return cmds;
}
const read=()=>validate(JSON.parse(el("commands").value));
function update(cmds,record=true){validate(cmds);el("commands").value=JSON.stringify(cmds,null,2);preview();if(record)checkpoint();}
function preview(){
 const cmds=read();
 el("shape").setAttribute("d",cmds.map(c=>c.join(" ")).join(" "));
 el("handles").replaceChildren();
 for(const [j,c] of cmds.entries())for(let i=1;i<c.length;i+=2){
  const node=document.createElementNS("http://www.w3.org/2000/svg","circle");
  node.setAttribute("cx",c[i]);node.setAttribute("cy",c[i+1]);node.setAttribute("r",14);
  node.setAttribute("fill",i===c.length-2?"#67e8f9":"#fbbf24");
  node.setAttribute("tabindex","0");node.setAttribute("aria-label","Command "+(j+1)+" point "+((i+1)/2));
  node.dataset.command=j;node.dataset.point=i;node.style.cursor="grab";
  node.addEventListener("keydown",event=>{
   const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[event.key];if(!delta)return;
   event.preventDefault();const p=read(),step=event.shiftKey?10:1;
   p[j][i]=clamp(p[j][i]+delta[0]*step);p[j][i+1]=clamp(p[j][i+1]+delta[1]*step);update(p);
   el("handles").querySelector('[data-command="'+j+'"][data-point="'+i+'"]')?.focus();
  });
  el("handles").append(node);
 }
}
const clamp=v=>Math.max(-2048,Math.min(2048,Math.round(v)));
const canvas=el("canvas");
canvas.addEventListener("pointerdown",event=>{
 const target=event.target;
 if(drag||target.dataset.command===undefined||event.button!==0)return;
 event.preventDefault();
 drag={id:event.pointerId,j:Number(target.dataset.command),i:Number(target.dataset.point),before:read()};
 canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener("pointermove",event=>{
 if(!drag||drag.id!==event.pointerId)return;
 const matrix=el("handles").getScreenCTM();if(!matrix)return;
 const point=new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
 const cmds=read();cmds[drag.j][drag.i]=clamp(point.x);cmds[drag.j][drag.i+1]=clamp(point.y);update(cmds,false);
});
canvas.addEventListener("pointerup",event=>{if(drag?.id===event.pointerId){checkpoint();drag=null;}});
canvas.addEventListener("pointercancel",event=>{if(drag?.id===event.pointerId){const before=drag.before;drag=null;update(before,false);}});
canvas.addEventListener("lostpointercapture",()=>{if(drag){checkpoint();drag=null;}});
function action(fn){return ()=>{try{fn();checkpoint();el("status").textContent="OK";}catch(e){el("status").textContent=e.message;}};}
function sync(){
 el("glyphs").replaceChildren();
 for(const n of [...records.keys()].sort((a,b)=>a-b)){const o=document.createElement("option");o.value=n;o.textContent="U+"+n.toString(16).toUpperCase()+" · "+String.fromCodePoint(n);el("glyphs").append(o);}
 el("pairs").textContent=pairs.map(p=>"U+"+p.left.toString(16)+" / U+"+p.right.toString(16)+" : "+p.value).join("\n");
}
function checkRecord(g){
 if(!g||!scalar(g.codepoint)||!integer(g.advance,1,2048))throw Error("Invalid glyph");
 return {codepoint:g.codepoint,advance:g.advance,commands:validate(g.commands,true)};
}
function checkPairs(list,glyphs){
 if(!Array.isArray(list)||list.length>4096)throw Error("Invalid kerning list");
 const seen=new Set();
 return list.map(p=>{if(!p||!glyphs.has(p.left)||!glyphs.has(p.right)||!integer(p.value,-2048,2048))throw Error("Invalid kerning pair");const k=p.left+":"+p.right;if(seen.has(k))throw Error("Duplicate kerning pair");seen.add(k);return {left:p.left,right:p.right,value:p.value};});
}
function loadGlyph(g){el("code").value=g.codepoint;el("advance").value=g.advance;update(g.commands,false);}
function project(){
 const family=el("family").value;
 if(!familyOK(family)||!records.size)throw Error("Valid family and at least one saved glyph required");
 return {family,glyphs:[...records.values()],kerning:pairs};
}
el("append").onclick=action(()=>{const cmds=read(),op=el("op").value,raw=el("points").value.trim(),vals=raw?raw.split(/\s+/).map(Number):[];const next=[...cmds,[op,...vals]];validate(next);update(next);});
el("undo").onclick=action(()=>travel(undoStack,redoStack));
el("redo").onclick=action(()=>travel(redoStack,undoStack));
for(const id of ["family","code","advance","commands","glyphs"])el(id).addEventListener("change",()=>{try{if(id==="commands")preview();checkpoint();}catch(e){el("status").textContent=e.message;}});
el("preview").onclick=action(preview);
el("new").onclick=action(()=>update([]));
el("save").onclick=action(()=>{const g=checkRecord({codepoint:Number(el("code").value),advance:Number(el("advance").value),commands:read()});if(!records.has(g.codepoint)&&records.size>=256)throw Error("256 glyph limit");records.set(g.codepoint,g);sync();el("glyphs").value=g.codepoint;});
el("load").onclick=action(()=>{const g=records.get(Number(el("glyphs").value));if(!g)throw Error("No saved glyph");loadGlyph(g);});
el("delete").onclick=action(()=>{const n=Number(el("glyphs").value);if(!records.delete(n))throw Error("No saved glyph");pairs=pairs.filter(p=>p.left!==n&&p.right!==n);sync();});
el("kernSave").onclick=action(()=>{const p={left:Number(el("left").value),right:Number(el("right").value),value:Number(el("kern").value)};if(!records.has(p.left)||!records.has(p.right)||!integer(p.value,-2048,2048))throw Error("Save both glyphs and enter valid adjustment");const next=pairs.filter(q=>q.left!==p.left||q.right!==p.right);if(p.value!==0)next.push(p);pairs=checkPairs(next,records);sync();});
el("export").onclick=action(()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(project(),null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="font-project.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
function applyProject(p){
 if(!p||!familyOK(p.family)||!Array.isArray(p.glyphs)||!p.glyphs.length||p.glyphs.length>256)throw Error("Invalid project");
 const next=new Map();for(const item of p.glyphs){const g=checkRecord(item);if(next.has(g.codepoint))throw Error("Duplicate glyph");next.set(g.codepoint,g);}
 const nextPairs=checkPairs(p.kerning===undefined?[]:p.kerning,next);
 records.clear();for(const [n,g] of next)records.set(n,g);pairs=nextPairs;el("family").value=p.family;sync();const g=records.values().next().value;el("glyphs").value=g.codepoint;loadGlyph(g);
}
function slotKey(){const slot=el("slot").value;if(!/^[A-Za-z0-9_-]{1,48}$/.test(slot))throw Error("Invalid slot name");return "cryofont.project.v1."+slot;}
el("localSave").onclick=action(()=>{const raw=JSON.stringify(project());if(new TextEncoder().encode(raw).length>4*1024*1024)throw Error("Project exceeds 4 MiB");localStorage.setItem(slotKey(),raw);});
el("localLoad").onclick=action(()=>{const raw=localStorage.getItem(slotKey());if(raw===null)throw Error("No saved project");if(new TextEncoder().encode(raw).length>4*1024*1024)throw Error("Project exceeds 4 MiB");++importRevision;applyProject(JSON.parse(raw));});
el("localDelete").onclick=action(()=>localStorage.removeItem(slotKey()));
const legacyKey="cryopg.fontslab.project.v1";
el("persist").onclick=action(()=>{const raw=JSON.stringify(project());if(raw.length>2*1024*1024)throw Error("Local project exceeds 2 MiB");localStorage.setItem(legacyKey,raw);});
el("restore").onclick=action(()=>{const raw=localStorage.getItem(legacyKey);if(!raw||raw.length>2*1024*1024)throw Error("No valid local project");++importRevision;applyProject(JSON.parse(raw));});
el("forget").onclick=action(()=>localStorage.removeItem(legacyKey));
el("import").addEventListener("change",async()=>{
 const revision=++importRevision,file=el("import").files[0];if(!file)return;
 try{
  if(file.size>4*1024*1024)throw Error("Project exceeds 4 MiB");
  const p=JSON.parse(await file.text());
  if(revision!==importRevision)return;
  applyProject(p);checkpoint();el("status").textContent="Project imported";
 }catch(e){if(revision===importRevision)el("status").textContent=e.message;}
 finally{if(revision===importRevision)el("import").value="";}
});
action(preview)();
