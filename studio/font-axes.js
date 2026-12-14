"use strict";
function readFontAxes(buffer){
 const v=new DataView(buffer);
 const need=(o,n)=>{if(o<0||n<0||o+n>v.byteLength)throw Error("Invalid font bounds");};
 const tag=o=>{need(o,4);return String.fromCharCode(...new Uint8Array(buffer,o,4));};
 const u16=o=>{need(o,2);return v.getUint16(o);};
 const u32=o=>{need(o,4);return v.getUint32(o);};
 const fixed=o=>{need(o,4);return v.getInt32(o)/65536;};
 need(0,12);if(tag(0)!=="OTTO"&&u32(0)!==0x10000)return null;
 const count=u16(4);if(count>4096)throw Error("Too many tables");need(12,count*16);
 let table=null;
 for(let i=0;i<count;i++){const o=12+i*16;if(tag(o)==="fvar"){if(table)throw Error("Duplicate fvar");table={start:u32(o+8),length:u32(o+12)};}}
 if(!table)return [];
 const {start,length}=table;need(start,length);
 if(length<16||u16(start)!==1)throw Error("Invalid fvar header");
 const offset=u16(start+4),axes=u16(start+8),stride=u16(start+10);
 if(offset<16||axes>64||stride<20||offset+axes*stride>length)throw Error("Invalid axis records");
 const seen=new Set(),result=[];
 for(let i=0;i<axes;i++){const o=start+offset+i*stride;const name=tag(o),min=fixed(o+4),def=fixed(o+8),max=fixed(o+12);
  if(!/^[A-Za-z0-9 ]{4}$/.test(name)||seen.has(name)||min>def||def>max)throw Error("Invalid axis");
  seen.add(name);result.push({tag:name,min,default:def,max});
 }
 return result;
}
if(typeof module!=="undefined")module.exports={readFontAxes};
