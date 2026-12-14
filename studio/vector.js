"use strict";
const el=id=>document.getElementById(id);
const arity={M:2,L:2,Q:4,C:6,Z:0};
const records=new Map();
function read(){
 const cmds=JSON.parse(el("commands").value);
 if(!Array.isArray(cmds)||cmds.length>1024)throw Error("Invalid command count");
 let open=false,segments=0;
 for(const c of cmds){
  if(!Array.isArray(c)||!Object.hasOwn(arity,c[0])||c.length!==arity[c[0]]+1||!c.slice(1).every(v=>Number.isInteger(v)&&v>=-2048&&v<=2048))throw Error("Invalid command");
  if(c[0]==="M"){if(open)throw Error("Close contour first");open=true;segments=0;}
  else if(!open)throw Error("Start with M");
  else if(c[0]==="Z"){if(segments<2)throw Error("Need two segments");open=false;}
  else segments++;
 }
 return {cmds,open};
}
function preview(){
 const {cmds}=read();
 el("shape").setAttribute("d",cmds.map(c=>c.join(" ")).join(" "));
 el("handles").replaceChildren();
 for(const c of cmds)for(let i=1;i<c.length;i+=2){
  const node=document.createElementNS("http://www.w3.org/2000/svg","circle");
  node.setAttribute("cx",c[i]);node.setAttribute("cy",c[i+1]);node.setAttribute("r",8);el("handles").append(node);
 }
}
function action(fn){return ()=>{try{fn();el("status").textContent="OK";}catch(e){el("status").textContent=e.message;}};}
function sync(){el("glyphs").replaceChildren();for(const n of records.keys()){const o=document.createElement("option");o.value=n;o.textContent="U+"+n.toString(16).toUpperCase();el("glyphs").append(o);}}
el("append").onclick=action(()=>{const {cmds}=read();const op=el("op").value;const raw=el("points").value.trim();const vals=raw?raw.split(/\s+/).map(Number):[];if(vals.length!==arity[op]||!vals.every(v=>Number.isInteger(v)&&v>=-2048&&v<=2048))throw Error("Wrong coordinates");const previous=el("commands").value;el("commands").value=JSON.stringify([...cmds,[op,...vals]],null,2);try{preview();}catch(e){el("commands").value=previous;throw e;}});
el("undo").onclick=action(()=>{const {cmds}=read();cmds.pop();el("commands").value=JSON.stringify(cmds,null,2);preview();});
el("preview").onclick=action(preview);
el("new").onclick=action(()=>{el("commands").value="[]";preview();});
el("save").onclick=action(()=>{const {cmds,open}=read();const code=Number(el("code").value),advance=Number(el("advance").value);if(open||!Number.isInteger(code)||code<32||code>0x10ffff||(code>=0xd800&&code<=0xdfff)||!Number.isInteger(advance)||advance<1||advance>2048)throw Error("Close contours and validate Unicode/advance");if(!records.has(code)&&records.size>=256)throw Error("256 glyph limit");records.set(code,{codepoint:code,advance,commands:cmds});sync();});
el("load").onclick=action(()=>{const g=records.get(Number(el("glyphs").value));if(!g)throw Error("No saved glyph");el("code").value=g.codepoint;el("advance").value=g.advance;el("commands").value=JSON.stringify(g.commands,null,2);preview();});
el("export").onclick=action(()=>{if(!records.size)throw Error("Save at least one glyph");const family=el("family").value;if(!/^[A-Za-z0-9 -]{1,48}$/.test(family)||!/[A-Za-z0-9]/.test(family))throw Error("Invalid family");const url=URL.createObjectURL(new Blob([JSON.stringify({family,glyphs:[...records.values()]},null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="font-project.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
action(preview)();
