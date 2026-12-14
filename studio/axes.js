"use strict";
// Bounded SFNT fvar directory reader. WOFF/WOFF2 require decompression and are not inspected here.
function readAxes(buffer){
 const d=new DataView(buffer);
 if(d.byteLength<12)return [];
 const magic=d.getUint32(0);
 if(magic!==0x00010000&&magic!==0x4f54544f)return [];
 const count=d.getUint16(4);
 if(count>4096||12+16*count>d.byteLength)throw Error("Invalid SFNT directory");
 for(let i=0;i<count;i++){
  const p=12+16*i;if(d.getUint32(p)!==0x66766172)continue;
  const start=d.getUint32(p+8),length=d.getUint32(p+12);
  if(length<16||start+length>d.byteLength)throw Error("Invalid fvar bounds");
  if(d.getUint16(start)!==1)throw Error("Unsupported fvar version");
  const offset=d.getUint16(start+4),n=d.getUint16(start+8),size=d.getUint16(start+10);
  if(offset<16||n>64||size<20||offset+n*size>length)throw Error("Invalid fvar axes");
  const axes=[],seen=new Set();
  for(let j=0;j<n;j++){
   const a=start+offset+j*size,tag=String.fromCharCode(...new Uint8Array(buffer,a,4));
   const min=d.getInt32(a+4)/65536,def=d.getInt32(a+8)/65536,max=d.getInt32(a+12)/65536;
   if(!/^[A-Za-z0-9]{4}$/.test(tag)||seen.has(tag)||min>def||def>max)throw Error("Invalid axis");
   seen.add(tag);axes.push({tag,min,def,max});
  }
  return axes;
 }
 return [];
}
if(typeof module!=="undefined")module.exports={readAxes};
