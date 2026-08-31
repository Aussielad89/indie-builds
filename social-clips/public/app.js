"use strict";
const $=(s)=>document.querySelector(s);
async function api(path,opts){const r=await fetch(path,opts);if(!r.ok){let m=r.statusText;try{m=(await r.json()).detail||m}catch(_){}throw new Error(m)}return r.json();}

async function init(){
  try{
    const b=await api("/api/backend");
    const el=$("#backend");
    el.textContent="backend: "+b.backend;
    if(b.backend!=="draft") el.classList.add("live");
  }catch(e){$("#backend").textContent="backend: ?";}
}

$("#run").addEventListener("click",async()=>{
  const media=$("#media").value.trim();
  const transcript=$("#transcript").value.trim();
  if(!media && !transcript){alert("Add a media path or paste a transcript.");return;}
  $("#status").textContent="Planning…"; $("#run").disabled=true;
  try{
    const res=await api("/api/process",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({media,transcript,target:$("#target").value,top_n:Number($("#top_n").value)})});
    render(res);
    $("#status").textContent=`${res.clips.length} clip(s) · ${res.candidates_considered} candidates · ${res.backend}`;
  }catch(e){$("#status").textContent="Error: "+e.message;}
  finally{$("#run").disabled=false;}
});

function render(res){
  const wrap=$("#clips");
  $("#empty").classList.toggle("hidden", (res.clips||[]).length>0);
  wrap.innerHTML=(res.clips||[]).map(c=>`
    <div class="clip">
      <div class="head"><span class="num">${c.index}</span><span class="cap">${esc(c.caption)}</span></div>
      <div class="meta">in ${c.in_point}s · out ${c.out_point}s · ${c.duration}s</div>
      <pre>${esc(c.command_plan)}</pre>
    </div>`).join("");
  if(!res.clips || !res.clips.length){
    if(res.message) $("#empty").textContent=res.message;
  }
}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}
init();
