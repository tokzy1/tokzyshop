(function(){
const REPO="tokzy1/tokzyshop",FILE="prices.js",$=s=>document.querySelector(s);
const e=x=>String(x).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const tok=()=>{try{return localStorage.getItem("gh_tok")||""}catch(x){return""}};
let S;
const st=document.createElement("style");
st.textContent="#adm{position:fixed;inset:0;z-index:99;background:#000;overflow:auto;padding:14px 14px 80px;color:#eaf0ff;font-family:-apple-system,Roboto,sans-serif}#adm .ah{display:flex;justify-content:space-between;align-items:center;font-size:18px;margin-bottom:12px}#adm button{background:#1d1d27;color:#eaf0ff;border:0;border-radius:10px;padding:9px 12px;font-size:14px}#adm input{background:#0f0f14;border:1px solid #1d1d27;border-radius:10px;color:#eaf0ff;padding:9px;font-size:14px;width:100%;min-width:0}#adm .ar{display:flex;gap:8px;align-items:center;margin:8px 0;font-size:13px}#adm .ar span{flex:1.3}#adm .ar input[type=checkbox]{width:auto}#adm details{background:#0f0f14;border-radius:14px;padding:10px 12px;margin:10px 0}#adm summary{font-weight:700;font-size:15px}#adm .as{width:100%;background:linear-gradient(135deg,#7c5cff,#22d3ee)!important;font-weight:700;padding:14px!important;margin-top:12px}#adm .ao{margin-top:18px;opacity:.7}#am{margin-top:10px;font-size:13px}";
document.head.appendChild(st);
function box(){let d=$("#adm");if(!d){d=document.createElement("div");d.id="adm";document.body.appendChild(d)}return d}
function msg(t,ok){const m=$("#am");if(m){m.textContent=t;m.style.color=ok?"#34d399":"#f87171"}}
function L(){box().innerHTML='<div class="ah"><b>🔐 Вход админа</b><button data-do="x">✕</button></div><p style="font-size:13px;opacity:.8;margin-bottom:10px">Вставь ключ GitHub (fine-grained token) для репозитория tokzyshop.</p><input id="tk" placeholder="github_pat_..."><button class="as" data-do="l">Войти</button><div id="am"></div>'}
function R(){
 let h='<div class="ah"><b>⚙️ Режим админа</b><button data-do="x">✕</button></div><div class="ar"><span>Наценка, ₽</span><input type="number" data-m value="'+S.m+'"></div>';
 CATS.forEach((c,ci)=>{
  h+='<details'+(S.op===ci?' open':'')+'><summary>'+e(c.ic+" "+c.n)+'</summary>';
  BASE[c.id].forEach((i,ii)=>{const k=c.id+"|"+i[0];
   h+='<div class="ar"><span>'+e(i[0])+'</span><input type="number" data-k="'+ci+'_'+ii+'" placeholder="'+(i[2]?i[2]+S.m:"цена")+'" value="'+(S.o[k]!=null?S.o[k]:"")+'"><label><input type="checkbox" data-h="'+ci+'_'+ii+'"'+(S.h.has(k)?" checked":"")+'> скрыть</label></div>'});
  S.a.forEach((a,ai)=>{if(a.c===c.id)h+='<div class="ar"><span>＋ '+e(a.n)+'</span><input type="number" data-a="'+ai+'" value="'+a.p+'"><button data-do="d" data-i="'+ai+'">🗑</button></div>'});
  h+='<div class="ar"><input id="an'+ci+'" placeholder="Новый товар"><input id="ap'+ci+'" type="number" placeholder="цена ₽"><button data-do="n" data-c="'+ci+'">＋</button></div></details>'});
 box().innerHTML=h+'<button class="as" data-do="s">💾 Опубликовать</button><div id="am"></div><button class="ao" data-do="o">Выйти (удалить ключ)</button>';
}
async function save(){
 const txt="// Файл создаёт админ-режим. Можно править и руками.\nwindow.MARKUP = "+S.m+";\nwindow.OVR = "+JSON.stringify(S.o)+";\nwindow.ADD = "+JSON.stringify(S.a)+";\nwindow.HIDE = "+JSON.stringify([...S.h])+";\n";
 const u="https://api.github.com/repos/"+REPO+"/contents/"+FILE,H={Authorization:"Bearer "+tok(),Accept:"application/vnd.github+json"};
 let sha;const g=await fetch(u,{headers:H});
 if(g.ok)sha=(await g.json()).sha;else if(g.status!==404)throw g.status;
 const r=await fetch(u,{method:"PUT",headers:H,body:JSON.stringify({message:"prices via admin",content:btoa(unescape(encodeURIComponent(txt))),sha})});
 if(!r.ok)throw r.status;
}
window.openAdmin=function(){
 S={m:window.MARKUP==null?50:window.MARKUP,o:Object.assign({},window.OVR||{}),a:(window.ADD||[]).map(a=>Object.assign({},a)),h:new Set(window.HIDE||[]),op:-1};
 tok()?R():L();
};
document.addEventListener("input",ev=>{const t=ev.target;if(!t.closest||!t.closest("#adm"))return;
 if(t.hasAttribute("data-m"))S.m=+t.value||0;
 else if(t.dataset.k){const p=t.dataset.k.split("_"),k=CATS[p[0]].id+"|"+BASE[CATS[p[0]].id][p[1]][0];if(t.value==="")delete S.o[k];else S.o[k]=+t.value}
 else if(t.dataset.a)S.a[t.dataset.a].p=+t.value||0});
document.addEventListener("change",ev=>{const t=ev.target;if(!t.dataset||t.dataset.h==null||!t.closest("#adm"))return;
 const p=t.dataset.h.split("_"),k=CATS[p[0]].id+"|"+BASE[CATS[p[0]].id][p[1]][0];t.checked?S.h.add(k):S.h.delete(k)});
document.addEventListener("click",async ev=>{const b=ev.target.closest&&ev.target.closest("#adm [data-do]");if(!b)return;
 const a=b.dataset.do;
 if(a==="x"){$("#adm").remove();return}
 if(a==="o"){try{localStorage.removeItem("gh_tok")}catch(x){}L();return}
 if(a==="l"){const v=$("#tk").value.trim();msg("Проверяю…",1);
  try{const r=await fetch("https://api.github.com/repos/"+REPO,{headers:{Authorization:"Bearer "+v}});if(!r.ok)throw 0;localStorage.setItem("gh_tok",v);R()}catch(x){msg("Ключ не подошёл",0)}return}
 if(a==="d"){S.a.splice(+b.dataset.i,1);R();return}
 if(a==="n"){const ci=+b.dataset.c,n=$("#an"+ci).value.trim(),p=+$("#ap"+ci).value;if(!n||!p)return;S.a.push({c:CATS[ci].id,n,d:"",p});S.op=ci;R();return}
 if(a==="s"){msg("Сохраняю…",1);try{await save();msg("✅ Опубликовано. Сайт обновится через 1–2 минуты",1)}catch(x){msg("Ошибка сохранения: "+x,0)}}
});
})();
