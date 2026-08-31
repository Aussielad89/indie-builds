"use strict";
const $=(s)=>document.querySelector(s);
const state={items:[],targets:[]};

async function api(path,opts){const r=await fetch(path,opts);if(!r.ok){let m=r.statusText;try{m=(await r.json()).detail||m}catch(_){}throw new Error(m)}return r.json();}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}

async function init(){
  try{
    const {models}=await api("/api/models");
    $("#model").innerHTML=models.map(m=>`<option value="${esc(m)}"${m.includes("phi4-mini")?" selected":""}>${esc(m)}</option>`).join("");
    const {targets}=await api("/api/targets");
    state.targets=targets;
    $("#targets").innerHTML=targets.map(t=>`<span class="tchip ${t.mode}">${esc(t.target?.toUpperCase()||"")} · ${t.mode}${t.mode==="draft"?" (draft)":""}</span>`).join("");
    $("#target").innerHTML=targets.map(t=>`<option value="${esc(t.target||"")}">${esc((t.target||"").toUpperCase())}</option>`).join("");
  }catch(e){$("#status").textContent="init error: "+e.message;}
}

$("#extract").addEventListener("click",async()=>{
  const t=$("#transcript").value.trim();
  if(!t){$("#status").textContent="Paste a transcript first.";return;}
  $("#status").textContent="Extracting with "+($("#model").value)+"…";
  $("#extract").disabled=true;
  try{
    const res=await api("/api/process",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({transcript:t,model:$("#model").value})});
    state.items=res.items||[];
    render();
    $("#status").textContent=`Found ${state.items.length} action item(s).`;
  }catch(e){$("#status").textContent="Error: "+e.message;}
  finally{$("#extract").disabled=false;}
});

function render(){
  const wrap=$("#items");
  $("#empty").classList.toggle("hidden",state.items.length>0);
  $("#push-row").classList.toggle("hidden",state.items.length===0);
  wrap.innerHTML=state.items.map((it,i)=>`
    <label class="item">
      <input type="checkbox" data-i="${i}" checked>
      <div class="body">
        <div class="title">${esc(it.title)}</div>
        <div class="meta">
          <span class="badge ${esc(it.priority)}">${esc(it.priority)}</span>
          <span>👤 ${esc(it.assignee)}</span>
          ${it.due?`<span>📅 ${esc(it.due)}</span>`:""}
          ${(it.tags||[]).map(t=>`<span class="tag">#${esc(t)}</span>`).join("")}
          ${it.notes?`<span>· ${esc(it.notes)}</span>`:""}
        </div>
      </div>
    </label>`).join("");
}

$("#push").addEventListener("click",async()=>{
  const sel=state.items.filter((_,i)=>document.querySelector(`input[data-i="${i}"]`)?.checked);
  if(!sel.length){$("#push-status").textContent="Select at least one item.";return;}
  const target=$("#target").value;
  $("#push-status").textContent="Pushing to "+target+"…";
  $("#push").disabled=true;
  try{
    const res=await api("/api/push",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({target,items:sel})});
    $("#result").classList.remove("hidden");
    $("#result").textContent=JSON.stringify(res,null,2);
    const mode=res.results?.[0]?.mode||"?";
    $("#push-status").textContent=`Done (${mode} mode).`;
  }catch(e){$("#push-status").textContent="Error: "+e.message;}
  finally{$("#push").disabled=false;}
});

init();
