"use strict";
// Bounded SFNT fvar metadata reader. No decompression or outline parsing.
function readAxes(buffer){
 const v=new DataView(buffer);
 if(v.byteLength<12)return [];
 const signature=v.getUint32(0);
 if(signature!==0x00010000&&signature!==0x4f54544f)return [];
 const count=v.getUint16(4);
 if(count>4096||12+16*count>v.byteLength)throw Error("Invalid SFNT directory");
 let offset=-1,length=0;
 for(let i=0;i<count;i++){
  const p=12+16*i;
  if(v.getUint32(p)===0x66766172){
   if(offset!==-1)throw Error("Duplicate fvar");
   offset=v.getUint32(p+8);length=v.getUint32(p+12);
  }
 }
 if(offset<0)return [];
 if(length<16||offset<12+16*count||offset+length>v.byteLength||v.getUint16(offset)!==1)throw Error("Invalid fvar bounds/header");
 const start=v.getUint16(offset+4),n=v.getUint16(offset+8),stride=v.getUint16(offset+10);
 if(start<16||n>64||stride<20||start+n*stride>length)throw Error("Invalid fvar records");
 const axes=[],tags=new Set();
 for(let i=0;i<n;i++){
  const p=offset+start+i*stride,tag=String.fromCharCode(...new Uint8Array(buffer,p,4));
  const min=v.getInt32(p+4)/65536,def=v.getInt32(p+8)/65536,max=v.getInt32(p+12)/65536;
  if(!/^[A-Za-z0-9 ]{4}$/.test(tag)||tags.has(tag)||min>def||def>max)throw Error("Invalid axis");
  tags.add(tag);axes.push({tag,min,def,max});
 }
 return axes;
}
if(typeof module!=="undefined")module.exports={readAxes};
