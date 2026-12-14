"use strict";
const byId = id => document.getElementById(id);
let face = null;
let revision = 0;
function render() {
  const preview = byId("preview");
  preview.textContent = byId("sample").value;
  preview.style.fontSize = byId("size").value + "px";
  byId("sizeValue").textContent = byId("size").value + " px";
  preview.style.fontWeight = byId("weight").value;
  preview.dir = byId("dir").value;
}
for (const id of ["sample", "size", "weight", "dir"]) byId(id).addEventListener("input", render);
byId("file").addEventListener("change", async () => {
  const current = ++revision;
  const file = byId("file").files[0];
  if (!file) return;
  if (file.size > 64 * 1024 * 1024) { byId("status").textContent = "File exceeds 64 MiB"; return; }
  try {
    const next = new FontFace("CryoLocal" + current, await file.arrayBuffer(), {weight:"100 900"});
    await next.load();
    if (revision !== current) return;
    if (face) document.fonts.delete(face);
    face = next;
    document.fonts.add(face);
    byId("preview").style.fontFamily = face.family + ", sans-serif";
    byId("status").textContent = file.name + " loaded locally";
  } catch (error) {
    if (revision === current) byId("status").textContent = "Font could not be loaded.";
  }
});
byId("reset").addEventListener("click", () => {
  revision++;
  if (face) document.fonts.delete(face);
  face = null;
  byId("file").value = "";
  byId("preview").style.fontFamily = "";
  byId("size").value = 48;
  byId("weight").value = 400;
  byId("dir").value = "auto";
  byId("status").textContent = "Reset";
  render();
});
render();
