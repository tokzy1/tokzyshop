(function(){
const REPO="tokzy1/tokzyshop",FILE="prices.js",API="https://api.github.com/repos/"+REPO+"/contents/",$=s=>document.querySelector(s);
const e=x=>String(x).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const tok=()=>{try{return localStorage.getItem("gh_tok")||""}catch(x){return""}};
const HD=()=>({Authorization:"Bearer "+tok(),Accept:"application/vnd.github+json"});
const PAL=["#ec4899,#9d174d","#0ea5e9,#0c4a6e","#84cc16,#3f6212","#eab308,#854d0e","#8b5cf6,#4c1d95"];
let S;
const st=document.createElement("style");
st.textContent="#adm{position:fixed;inset:0;z-index:99;background:#000;overflow:auto;padding:14px 14px 80px;color:#eaf0ff;font-family:-apple-system,Roboto,sans-serif}#adm .ah{display:flex;justify-content:space-between;align-items:center;font-size:18px;margin-bottom:12px}#adm button,#adm select{background:#1d1d27;color:#eaf0ff;border:0;border-radius:10px;padding:9px 12px;font-size:14px}#adm input{background:#0f0f14;border:1px solid #1d1d27;border-radius:10px;color:#eaf0ff;padding:9px;font-size:14px;width:100%;min-width:0}#adm .ar{display:flex;gap:8px;align-items:center;margin:8px 0;font-size:13px}#adm .ar span{flex:1.3}#adm .ar input[type=checkbox]{width:auto}#adm details{background:#0f0f14;border-radius:14px;padding:10px 12px;margin:10px 0}#adm summary{font-weight:700;font-size:15px}#adm .as{width:100%;background:linear-gradient(135deg,#7c5cff,#22d3ee)!important;font-weight:700;padding:14px!important;margin-top:12px}#adm .ao{margin-top:18px;opacity:.7}#am{margin-top:10px;font-size:13px}";
document.head.appendChild(st);
const box=()=>{let d=$("#adm");if(!d){d=document.createElement("div");d.id="adm";document.body.appendChild(d)}return d};
function msg(t,ok){const m=$("#am");if(m){m.textContent=t;m.style.color=ok?"#34d399":"#f87171"}}
function L(){box().innerHTML='<div class="ah"><b>🔐 Вход админа</b><button data-do="x">✕</button></div><p style="font-size:13px;opacity:.8;margin-bottom:10px">Вставь ключ GitHub (fine-grained token) для репозитория tokzyshop.</p><input id="tk" type="password" autocomplete="off" placeholder="github_pat_..."><button class="as" data-do="l">Войти</button><div id="am"></div>'}
const ciOf=c=>c[0]==="a"?CATS.findIndex(x=>x.id===S.a[+c.slice(1)].c):+c.split("_")[0];
const keyOf=c=>{if(c[0]==="a"){const a=S.a[+c.slice(1)];return a.c+"|"+a.n}const p=c.split("_");return CATS[p[0]].id+"|"+BASE[CATS[p[0]].id][p[1]][0]};
const PB=(t,c,l)=>'<button data-do="p" data-t="'+t+'" data-c="'+c+'">'+(l||"🖼")+'</button>';
function R(){
 let h='<div class="ah"><b>⚙️ Режим админа</b><button data-do="x">✕</button></div><div class="ar"><span>Наценка, ₽</span><input type="number" data-m value="'+S.m+'"></div>'+
 '<details><summary>➕ Новая игра или сервис</summary><div class="ar"><input id="nn" placeholder="Название"><input id="ne" placeholder="😀" style="max-width:60px"></div><div class="ar"><select id="nt"><option value="g">Игра</option><option value="s">Сервис</option></select><button data-do="g">Добавить</button></div></details>';
 CATS.forEach((c,ci)=>{
  h+='<details'+(S.op===ci?' open':'')+'><summary>'+e(c.ic+" "+c.n)+'</summary>'+
  '<div class="ar"><span>Логотип игры</span>'+PB("cat",ci,"🖼 Выбрать")+'</div><div class="ar"><span>Иконка всех товаров</span>'+PB("icon",ci,"🖼 Выбрать")+'</div>';
  BASE[c.id].forEach((i,ii)=>{const k=c.id+"|"+i[0];
   h+='<div class="ar"><span>'+e(i[0])+'</span><input type="number" data-k="'+ci+'_'+ii+'" placeholder="'+(i[2]?i[2]+S.m:"цена")+'" value="'+(S.o[k]!=null?S.o[k]:"")+'">'+PB("item",ci+"_"+ii)+'<label><input type="checkbox" data-h="'+ci+'_'+ii+'"'+(S.h.has(k)?" checked":"")+'> скрыть</label></div>'});
  S.a.forEach((a,ai)=>{if(a.c===c.id)h+='<div class="ar"><span>＋ '+e(a.n)+'</span><input type="number" data-a="'+ai+'" value="'+a.p+'">'+PB("item","a"+ai)+'<button data-do="d" data-i="'+ai+'">🗑</button></div>'});
  h+='<div class="ar"><input id="an'+ci+'" placeholder="Новый товар"><input id="ap'+ci+'" type="number" placeholder="цена ₽"><button data-do="n" data-c="'+ci+'">＋</button></div>';
  if(S.nc.some(n=>n.id===c.id))h+='<button data-do="dg" data-c="'+ci+'">🗑 Удалить эту игру</button>';
  h+='</details>'});
 box().innerHTML=h+'<input type="file" id="af" accept="image/*" hidden><button class="as" data-do="s">💾 Опубликовать</button><div id="am"></div><button class="ao" data-do="o">Выйти (удалить ключ)</button>';
}
const b64=t=>btoa(unescape(encodeURIComponent(t)));
async function save(){
 const txt="// Файл создаёт админ-режим. Можно править и руками.\nwindow.MARKUP = "+S.m+";\nwindow.OVR = "+JSON.stringify(S.o)+";\nwindow.ADD = "+JSON.stringify(S.a)+";\nwindow.HIDE = "+JSON.stringify([...S.h])+";\nwindow.IMGS = "+JSON.stringify(S.im)+";\nwindow.NEWCAT = "+JSON.stringify(S.nc)+";\n";
 let sha;const g=await fetch(API+FILE,{headers:HD()});
 if(g.ok)sha=(await g.json()).sha;else if(g.status!==404)throw g.status;
 const r=await fetch(API+FILE,{method:"PUT",headers:HD(),body:JSON.stringify({message:"prices via admin",content:b64(txt),sha})});
 if(!r.ok)throw r.status;
}
async function shrink(f,mx){const im=await createImageBitmap(f),r=Math.min(1,mx/Math.max(im.width,im.height)),c=document.createElement("canvas");c.width=Math.round(im.width*r);c.height=Math.round(im.height*r);c.getContext("2d").drawImage(im,0,0,c.width,c.height);return c.toDataURL("image/png").split(",")[1]}
window.openAdmin=function(){
 const u=(window.Telegram&&Telegram.WebApp&&Telegram.WebApp.initDataUnsafe&&Telegram.WebApp.initDataUnsafe.user)||{};if((u.username||"").toLowerCase()!=="tt_tokzy")return;
 const M=window.IMGS||{};
 S={m:window.MARKUP==null?50:window.MARKUP,o:Object.assign({},window.OVR||{}),a:(window.ADD||[]).map(a=>Object.assign({},a)),h:new Set(window.HIDE||[]),nc:(window.NEWCAT||[]).map(n=>Object.assign({},n)),im:{cat:Object.assign({},M.cat),icon:Object.assign({},M.icon),item:Object.assign({},M.item)},op:-1};
 tok()?R():L();
};
document.addEventListener("input",ev=>{const t=ev.target;if(!t.closest||!t.closest("#adm"))return;
 if(t.hasAttribute("data-m"))S.m=+t.value||0;
 else if(t.dataset.k){const k=keyOf(t.dataset.k);if(t.value==="")delete S.o[k];else S.o[k]=+t.value}
 else if(t.dataset.a)S.a[t.dataset.a].p=+t.value||0});
document.addEventListener("change",async ev=>{const t=ev.target;if(!t.closest||!t.closest("#adm"))return;
 if(t.dataset.h!=null&&t.dataset.h!==""){const k=keyOf(t.dataset.h);t.checked?S.h.add(k):S.h.delete(k);return}
 if(t.id!=="af"||!t.files[0])return;
 const f=t.files[0],k=S.pk;t.value="";msg("Загружаю картинку…",1);
 try{const name="img/u"+Date.now()+".png",r=await fetch(API+name,{method:"PUT",headers:HD(),body:JSON.stringify({message:"icon",content:await shrink(f,k.t==="cat"?400:256)})});if(!r.ok)throw r.status;
  const ci=k.t==="item"?ciOf(k.c):+k.c;
  if(k.t==="cat")S.im.cat[CATS[ci].id]=name;else if(k.t==="icon")S.im.icon[CATS[ci].id]=name;else S.im.item[keyOf(k.c)]=name;
  S.op=ci;R();msg("✅ Картинка загружена. Нажми «Опубликовать»",1)}catch(x){msg("Ошибка загрузки: "+x,0)}});
document.addEventListener("click",async ev=>{const b=ev.target.closest&&ev.target.closest("#adm [data-do]");if(!b)return;
 const a=b.dataset.do;
 if(a==="x"){$("#adm").remove();return}
 if(a==="o"){try{localStorage.removeItem("gh_tok")}catch(x){}L();return}
 if(a==="l"){const v=$("#tk").value.trim();msg("Проверяю…",1);
  try{const r=await fetch("https://api.github.com/repos/"+REPO,{headers:{Authorization:"Bearer "+v}});if(!r.ok)throw 0;localStorage.setItem("gh_tok",v);R()}catch(x){msg("Ключ не подошёл",0)}return}
 if(a==="p"){S.pk={t:b.dataset.t,c:b.dataset.c};$("#af").click();return}
 if(a==="d"){S.a.splice(+b.dataset.i,1);R();return}
 if(a==="n"){const ci=+b.dataset.c,n=$("#an"+ci).value.trim(),p=+$("#ap"+ci).value;if(!n||!p)return;S.a.push({c:CATS[ci].id,n,d:"",p});S.op=ci;R();return}
 if(a==="g"){const n=$("#nn").value.trim();if(!n)return;const ic=$("#ne").value.trim()||"🎮",o={id:"n"+Date.now().toString(36),n,ic,t:$("#nt").value,c:PAL[S.nc.length%5]};S.nc.push(o);CATS.push(Object.assign({s:"",pi:ic,items:[]},o));BASE[o.id]=[];S.op=CATS.length-1;R();return}
 if(a==="dg"){const ci=+b.dataset.c,id=CATS[ci].id;S.nc=S.nc.filter(n=>n.id!==id);S.a=S.a.filter(x=>x.c!==id);CATS.splice(ci,1);delete BASE[id];R();return}
 if(a==="s"){msg("Сохраняю…",1);try{await save();msg("✅ Опубликовано. Сайт обновится через 1–2 минуты",1)}catch(x){msg("Ошибка сохранения: "+x,0)}}
});
})();
