"use strict";
const grid=document.getElementById("grid");
const state=Array(256).fill(false);
function paint(i,b){b.setAttribute("aria-pressed",String(state[i]));b.style.background=state[i]?"#67e8f9":"#1e293b";}
for(let i=0;i<256;i++){const b=document.createElement("button");b.type="button";b.style.aspectRatio="1";b.style.padding="0";b.setAttribute("aria-label","Row "+(Math.floor(i/16)+1)+" column "+(i%16+1));paint(i,b);b.onclick=()=>{state[i]=!state[i];paint(i,b);};grid.append(b);}
document.getElementById("clear").onclick=()=>{state.fill(false);Array.from(grid.children).forEach((b,i)=>paint(i,b));};
document.getElementById("download").onclick=()=>{const rects=state.map((on,i)=>on?'<rect x="'+(i%16)+'" y="'+Math.floor(i/16)+'" width="1" height="1"/>':"").join("");const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">'+rects+'</svg>';const url=URL.createObjectURL(new Blob([svg],{type:"image/svg+xml"}));const a=document.createElement("a");a.href=url;a.download="glyph.svg";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
