"use strict";
const $=(s)=>document.querySelector(s);
async function api(path,opts){const r=await fetch(path,opts);if(!r.ok){let m=r.statusText;try{m=(await r.json()).detail||m}catch(_){}throw new Error(m)}return r.json();}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}

async function init(){
  try{
    const {models}=await api("/api/models");
    $("#model").innerHTML=models.map(m=>`<option value="${esc(m)}"${m.includes("phi4-mini")?" selected":""}>${esc(m)}</option>`).join("");
  }catch(e){$("#status").textContent="init error: "+e.message;}
}

$("#extract").addEventListener("click",async()=>{
  const html=$("#html").value;
  if(!html.trim()){alert("Paste some HTML first.");return;}
  const o=$("#outline"); o.classList.remove("hidden");
  o.textContent="extracting…";
  try{
    const {outline}=await api("/api/extract",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({html})});
    o.textContent=outline||"(no elements detected)";
  }catch(e){o.textContent="Error: "+e.message;}
});

$("#gen").addEventListener("click",async()=>{
  const html=$("#html").value;
  if(!html.trim()){alert("Paste some HTML first.");return;}
  $("#status").textContent="Generating ("+$("#model").value+", "+$("#framework").value+")…";
  $("#gen").disabled=true;
  try{
    const res=await api("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({html,framework:$("#framework").value,model:$("#model").value})});
    $("#code").textContent=res.code||res.raw||"(empty)";
    $("#status").textContent="Done."+(res.code?"":" (raw shown)");
  }catch(e){$("#status").textContent="Error: "+e.message;}
  finally{$("#gen").disabled=false;}
});

$("#copy").addEventListener("click",async()=>{
  try{await navigator.clipboard.writeText($("#code").textContent);$("#copy").textContent="Copied!";setTimeout(()=>$("#copy").textContent="Copy code",1400);}catch(_){}
});

$("#preview").addEventListener("click",()=>{
  const fw=$("#framework").value;
  if(fw==="react"){alert("React preview needs a build step — copy the code into a React playground (e.g. CodeSandbox). HTML/Tailwind preview live here.");return;}
  const code=$("#code").textContent;
  if(!code||code.startsWith("//")){alert("Generate code first.");return;}
  const doc = fw==="tailwind" ? code : code;
  const blob="<!DOCTYPE html><html><head><meta charset='utf-8'></head><body>"+doc+"</body></html>";
  const f=$("#frame");
  f.srcdoc=blob;
});

init();
