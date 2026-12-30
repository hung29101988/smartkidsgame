/* 字卡（中文、英文 N班–K3 共用）。頁面先寫 window.CARDS={title, tall（圖係 3:4 直度就寫 1）, v（換咗圖就加 1，唔會見到舊圖）, deck:[{c:"字",e:"emoji",w:"詞"}…]}（w 可以唔寫；有就喺字下面寫埋個詞，讀「左，左邊嘅左」），圖喺嗰頁嘅 img/01.jpg…
   睇圖 → 揭字 → 下一張；每 5 張有個小測驗（聽音、認字、揀圖），做完兩個測驗有一張貼紙。玩 10 分鐘抖 10 分鐘，同其他遊戲共用計時。要先載入 kidfun.js
   英文卡寫 en:1：讀英文，w = 短句；每張寫 p = 圖："nose" → 嗰頁嘅 img/nose.jpg，"1/12" → 借用中文 K1 第 12 張圖（中文圖換咗要改 ZHV；中文卡都可以用 p）。opts = 測驗幾多幅圖揀一幅（預設 3，N班 2）*/
(()=>{
"use strict";
const { title, tall, en, opts:NOPT=3, v=1, deck:DECK } = window.CARDS, SET=5, $=id=>document.getElementById(id), wait=ms=>new Promise(r=>setTimeout(r,ms));
const css=document.createElement("style"); css.textContent=`
*{ margin:0; padding:0; box-sizing:border-box; -webkit-user-select:none; user-select:none; -webkit-tap-highlight-color:transparent; touch-action:manipulation; }
html,body{ height:100%; overflow:hidden; } body{ font-family:"PingFang HK","PingFang TC","Heiti TC","Microsoft JhengHei",sans-serif; background:#aee7ff; }
#fc{ position:fixed; inset:0; display:flex; flex-direction:column; overflow:hidden; }
#homeBtn{ position:fixed; top:1.8vmin; left:1.8vmin; z-index:60; width:8.5vmin; height:8.5vmin; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:4.6vmin; line-height:1; text-decoration:none; }
#fcTop{ flex:none; height:12vmin; padding:1.8vmin 1.8vmin 0 23vmin; display:flex; align-items:center; gap:2vmin; position:relative; z-index:5; }
#fcTitle{ font-family:'Baloo 2','Chiron GoRound TC',"PingFang HK",sans-serif; font-weight:900; font-size:5vmin; color:#fff; -webkit-text-stroke:1.2vmin #2b2f6b; paint-order:stroke fill; white-space:nowrap; }
#fcDots{ margin-left:auto; display:flex; align-items:center; gap:1vmin; background:rgba(43,47,107,.72); border:.5vmin solid #fff; border-radius:50vmax; padding:.9vmin 1.8vmin; }
#fcDots i{ width:2.6vmin; height:2.6vmin; border-radius:50%; background:rgba(255,255,255,.35); } #fcDots i.on{ background:#ffd34d; } #fcDots i.now{ background:#fff; box-shadow:0 0 0 .6vmin #ff6f94; }
#fcDots b{ font-size:4.2vmin; line-height:1; } #fcTop .kfBook{ position:static !important; flex:none; }
#fcStage{ flex:1; min-height:0; position:relative; z-index:3; display:flex; align-items:center; justify-content:center; padding:1vmin 0 2.4vmin; perspective:1400px; }
#fcCard{ height:min(100%,110vw,640px); aspect-ratio:3/4; position:relative; cursor:pointer; }
#fcIn{ position:absolute; inset:0; transform-style:preserve-3d; transition:transform .55s cubic-bezier(.34,.1,.2,1); } #fcCard.flip #fcIn{ transform:rotateY(180deg); }
.fcFace{ position:absolute; inset:0; backface-visibility:hidden; -webkit-backface-visibility:hidden; border-radius:6vmin; background:#fff; border:1.4vmin solid #fff; overflow:hidden; box-shadow:0 0 0 .6vmin rgba(43,47,107,.2),0 1.8vmin 0 #8aa6dc,0 3vmin 4vmin rgba(20,20,70,.35); display:flex; align-items:center; justify-content:center; }
#fcPic{ width:100%; height:100%; display:flex; align-items:center; justify-content:center; } #fcPic img{ width:100%; height:100%; object-fit:cover; border-radius:4.6vmin; } .fcEmo{ font-size:30vmin; line-height:1; }
.fcBack{ transform:rotateY(180deg); background:radial-gradient(#fff,#fff0c4); border-color:#ffd34d; } #fcZi{ font-weight:900; color:#d62a4c; font-size:min(46vmin,300px); line-height:1; }
.fcBack{ flex-direction:column; gap:3vmin; } #fcZi.two{ font-size:min(32vmin,210px); } #fcCi{ font-weight:900; color:#6b3503; font-size:min(12vmin,76px); line-height:1.25; padding:0 4vmin; border-radius:50vmax; background:#ffe27a; } #fcCi:empty{ display:none; } #fcQZi.two{ font-size:13.4vmin; }
#fcSay{ position:absolute; top:2vmin; right:2vmin; z-index:3; width:11vmin; height:11vmin; border:.7vmin solid #fff; border-radius:50%; background:linear-gradient(#ffe88a,#ffb52e); box-shadow:0 .9vmin 0 #c87a12; font-size:5.4vmin; line-height:1; cursor:pointer; } #fcSay:active{ transform:translateY(.5vmin); }
.fcTap{ position:absolute; left:50%; bottom:2vmin; font-size:9vmin; line-height:1; pointer-events:none; animation:fcTap 1.3s ease-in-out infinite; filter:drop-shadow(0 .4vmin .4vmin rgba(0,0,0,.3)); } @keyframes fcTap{ 0%,100%{ transform:translate(-50%,0) } 50%{ transform:translate(-50%,-2vmin) scale(.9) } }
#fcNav{ flex:none; position:relative; z-index:4; display:flex; align-items:center; justify-content:center; gap:5vmin; padding-bottom:calc(3vmin + env(safe-area-inset-bottom)); }
.fcBtn{ width:19vmin; height:19vmin; border:.9vmin solid #fff; border-radius:50%; background:linear-gradient(#ffe27a,#ff9d1f); box-shadow:0 1.3vmin 0 #b8640a,0 2.2vmin 2.4vmin rgba(20,20,70,.35); cursor:pointer; position:relative; flex:none; }
.fcBtn::before{ content:""; position:absolute; left:54%; top:50%; transform:translate(-50%,-50%); border-left:6vmin solid #7a3b00; border-top:4vmin solid transparent; border-bottom:4vmin solid transparent; } #fcPrev::before{ transform:translate(-62%,-50%) scaleX(-1); }
.fcBtn:active{ transform:translateY(.7vmin); box-shadow:0 .6vmin 0 #b8640a; } .fcBtn[disabled]{ opacity:.4; }
.fcGirl{ position:relative; width:34vmin; height:30vmin; flex:none; pointer-events:none; animation:fcBob 2s ease-in-out infinite; } .fcGirl img{ position:absolute; left:50%; bottom:-10%; width:128%; margin-left:-64%; visibility:hidden; } .fcGirl img.on{ visibility:visible; } @keyframes fcBob{ 50%{ transform:translateY(-1.2vmin) } }
@media (min-aspect-ratio:1/1){ #fcNav{ position:absolute; inset:0; padding:0; pointer-events:none; } .fcBtn{ position:absolute; top:44%; pointer-events:auto; width:16vmin; height:16vmin; } #fcPrev{ left:5vw; } #fcNext{ right:5vw; } #fcNav .fcGirl{ position:absolute; left:2vw; bottom:1vmin; width:32vmin; height:32vmin; } #fcPrev{ top:26%; } #fcNext{ top:40%; } }
#fcQuiz{ position:fixed; inset:0; z-index:40; display:none; flex-direction:column; align-items:center; justify-content:center; gap:3vmin; background:radial-gradient(#8a68e8,#4a2fb0); } #fcQuiz.show{ display:flex; }
#fcAsk{ display:flex; align-items:center; gap:3vmin; } #fcQZi{ width:30vmin; height:30vmin; border:1.2vmin solid #ffd34d; border-radius:6vmin; background:#fff; color:#d62a4c; font-weight:900; font-size:22vmin; line-height:1; font-family:inherit; cursor:pointer; box-shadow:0 1.4vmin 0 #b8860a; position:relative; } #fcQZi::after{ content:"🔊"; position:absolute; right:-3vmin; bottom:-3vmin; font-size:5vmin; width:9vmin; height:9vmin; line-height:9vmin; border-radius:50%; background:#fff; }
#fc.en #fcZi,#fcQuiz.en #fcQZi{ font-family:Andika,"Chalkboard SE","Comic Sans MS",sans-serif; font-weight:700; } #fc.en #fcZi{ color:#1f5fd0; white-space:nowrap; line-height:1.3; } #fc.en .fcBack{ background:radial-gradient(#fff,#d9efff); border-color:#6fc0ff; }
#fc.en #fcCi{ font-family:Andika,"Chalkboard SE","Comic Sans MS",sans-serif; padding:.12em .7em; white-space:nowrap; } #fcQuiz.en #fcQZi{ width:auto; min-width:30vmin; height:22vmin; padding:0 .4em; color:#1f5fd0; white-space:nowrap; }
#fcOpts{ display:flex; gap:3vmin; } #fcOpts button{ width:min(29vw,38vmin); aspect-ratio:1; border:1.2vmin solid #fff; border-radius:5vmin; overflow:hidden; background:#fff; box-shadow:0 1.4vmin 0 #2a1a78; cursor:pointer; padding:0; transition:transform .15s,opacity .2s; } #fcOpts img{ width:100%; height:100%; object-fit:contain; display:block; }
#fcOpts.tall button{ aspect-ratio:3/4; } #fcOpts.tall img{ object-fit:cover; }
#fcOpts .ok{ border-color:#35cc62; transform:scale(1.08); } #fcOpts .no{ opacity:.35; transform:scale(.92); }
#restScreen{ position:fixed; inset:0; z-index:200; display:none; flex-direction:column; align-items:center; justify-content:center; gap:3vmin; color:#fff; text-align:center; overflow:hidden; background:radial-gradient(circle at 50% 32%,#41527f 0%,#28305a 52%,#161a35 100%); } #restScreen.show{ display:flex; }
#restScreen .star{ position:absolute; opacity:.5; font-size:3vmin; animation:fcTwinkle 2.6s ease-in-out infinite; } @keyframes fcTwinkle{ 0%,100%{ opacity:.2; transform:scale(.8) } 50%{ opacity:.9; transform:scale(1.1) } }
#restMoon{ font-size:22vmin; line-height:1; animation:fcBob 3.2s ease-in-out infinite; } #restTitle{ font-size:8vmin; font-weight:900; letter-spacing:1.5vmin; text-shadow:0 .8vmin 1.6vmin rgba(0,0,0,.4); } #restSub{ font-size:4.2vmin; opacity:.85; }
#restTimer{ font-size:15vmin; font-weight:900; font-variant-numeric:tabular-nums; background:rgba(255,255,255,.12); border:.5vmin solid rgba(255,255,255,.25); border-radius:5vmin; padding:.5vmin 6vmin; letter-spacing:.5vmin; }
@media (prefers-reduced-motion:reduce){ .fcGirl,.fcTap,#restMoon,#restScreen .star{ animation:none; } }`;
document.head.appendChild(css);
document.body.insertAdjacentHTML("beforeend",`<a id="homeBtn" href="../../" aria-label="返回主頁">🏠</a>
<div id="fc"${en?' class="en"':""}><div id="fcTop"><div id="fcTitle">${title}</div><div id="fcDots" aria-hidden="true"></div></div>
<div id="fcStage"><div id="fcCard"><div id="fcIn"><div class="fcFace"><div id="fcPic"></div><div class="fcTap">👆</div></div><div class="fcFace fcBack"><div id="fcZi"></div><div id="fcCi"></div></div></div><button id="fcSay" aria-label="讀多次">🔊</button></div></div>
<div id="fcNav"><button class="fcBtn" id="fcPrev" aria-label="上一張"></button><div class="fcGirl"></div><button class="fcBtn" id="fcNext" aria-label="下一張"></button></div></div>
<div id="fcQuiz"${en?' class="en"':""} role="dialog" aria-label="小測驗"><div id="fcAsk"><div class="fcGirl"></div><button id="fcQZi" aria-label="讀多次"></button></div><div id="fcOpts"${tall?' class="tall"':""}></div></div>
<div id="restScreen">${[[14,18],[22,78],[40,10],[30,60],[68,84],[74,24]].map(([t,l],i)=>`<span class="star" style="top:${t}%;left:${l}%;animation-delay:${i*.35}s">✦</span>`).join("")}<div id="restMoon">🌙</div><div id="restTitle">抖一抖</div><div id="restSub">合埋眼，休息吓</div><div id="restTimer">10:00</div></div>`);
const HOME=en?"english":"literacy"; KidFun.music(HOME,{beside:true}); KidFun.bookButton($("fcTop"));

/* 讀音：廣東話；英文卡嘅字讀英文 */
let voice=null, enVoice=null; const pickVoice=()=>{ const v=speechSynthesis.getVoices(); voice=v.find(x=>/zh-HK|yue|zh_HK/i.test(x.lang))||v.find(x=>/zh-TW|zh-Hant/i.test(x.lang))||v.find(x=>/^zh/i.test(x.lang))||null;
  const e=v.filter(x=>/^en/i.test(x.lang)), nice=/samantha|karen|martha|kate|serena|tessa|moira/i; enVoice=e.find(x=>nice.test(x.name)&&/GB/i.test(x.lang))||e.find(x=>nice.test(x.name))||e.find(x=>/GB/i.test(x.lang))||e[0]||null; };
if("speechSynthesis" in window){ pickVoice(); speechSynthesis.onvoiceschanged=pickVoice; }
const resting=()=>$("restScreen").classList.contains("show");
function speak(t,force,zh){ const E=en&&!zh, vo=E?enVoice:voice; if(!("speechSynthesis" in window)||(resting()&&!force)) return; try{ speechSynthesis.cancel(); const u=new SpeechSynthesisUtterance(t); u.lang=E?"en-GB":"zh-HK"; u.rate=.75; if(vo) u.voice=vo; speechSynthesis.speak(u); }catch(e){} }

/* 女仔：著住衣櫃嗰套衫喺隔籬打氣 */
let skin="", girlT=0;
function girls(){ const f=KidFun.fit(), k=f==="0"?"g0-":`f-${f}-`; if(k===skin) return; skin=k;
  document.querySelectorAll(".fcGirl").forEach(b=>{ b.innerHTML=["idle","win","hurt"].map((p,i)=>`<img data-p="${p}" class="${i?"":"on"}" src="/assets/art/3d/${k}${p}.webp?v=1" alt="" draggable="false">`).join(""); }); }
function girl(p,ms){ clearTimeout(girlT); document.querySelectorAll(".fcGirl img").forEach(i=>i.classList.toggle("on",i.dataset.p===p)); if(ms) girlT=setTimeout(()=>girl("idle"),ms); }

/* 背景：每 10 張換一個 */
const LAND=[["meadow",[["tree",9,30,26],["house",88,33,20],["flower",22,6,9],["tulip",78,5,9]]],["beach",[["umbrella",90,30,24],["🐚",24,6,6],["palm",10,31,30],["🦀",76,7,7]]],["forest",[["pine",9,31,28],["mushroom",24,6,10],["pine",91,31,26],["mushroom",78,8,9]]],["candy",[["crystal",9,30,16],["🦄",89,33,16],["flower",24,6,10],["mushroom",78,7,10]]]];
let land=-1; KidFun.preload(LAND.flatMap(l=>["back-"+l[0],"floor-"+l[0]])); KidFun.warmScenes(LAND.map(l=>l[1]));
function scenery(){ const n=Math.floor(idx/10)%LAND.length; if(n===land) return; land=n; KidFun.backdrop($("fc"),LAND[n][0],62); KidFun.scene($("fc"),$("fcTop"),LAND[n][1]); }

const nameOf=d=>en?(d.w?`${d.c}. ${d.w}`:d.c):d.w?`${d.c}，${d.w}嘅${d.c}`:d.c;   // 單字容易聽錯（長、開…），讀埋個詞就清楚
const ZHV={1:2,2:2,3:1};   // 中文 K1／K2／K3 圖版本
const src=i=>{ const p=DECK[i].p; if(p&&p.includes("/")){ const [k,n]=p.split("/"); return `../flashcard-k${k}/img/${n.padStart(2,"0")}.jpg?v=${ZHV[k]}`; } return `img/${p||String(i+1).padStart(2,"0")}.jpg?v=${v}`; };
/* 英文字有長有短：縮到啱闊（el 要 white-space:nowrap；room 連埋 padding） */
const pen=document.createElement("canvas").getContext("2d");
function fitTo(el,room,max){ el.style.fontSize=max+"px"; const cs=getComputedStyle(el), pad=parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight); pen.font=`${cs.fontWeight} ${max}px ${cs.fontFamily}`; const w=pen.measureText(el.textContent).width+pad; if(w>room) el.style.fontSize=max*room/w+"px"; }
function fitZi(){ if(!en) return; const W=card.clientWidth, vm=Math.min(innerWidth,innerHeight)/100; fitTo($("fcZi"),W*.84,W*.36); if($("fcCi").textContent) fitTo($("fcCi"),W*.88,W*.085); if($("fcQuiz").classList.contains("show")) fitTo($("fcQZi"),innerWidth-46*vm,12*vm); }
addEventListener("resize",()=>fitZi()); if(en&&document.fonts) document.fonts.load("700 40px Andika","abc").then(fitZi,()=>{});
const done=new Set(), card=$("fcCard");
let idx=0, tok=0, busy=false;
DECK.forEach((_,i)=>{ new Image().src=src(i); });
const flipped=()=>card.classList.contains("flip"), setOf=i=>Math.floor(i/SET);
function nav(){ $("fcPrev").disabled=idx===0&&!flipped();
  const s=setOf(idx)*SET, n=Math.min(SET,DECK.length-s); $("fcDots").innerHTML=Array.from({length:n},(_,i)=>`<i class="${s+i===idx?"now":s+i<idx?"on":""}"></i>`).join("")+`<b>${setOf(idx)%2?"🎁":"⭐"}</b>`; }
function render(){
  const inn=$("fcIn"), d=DECK[idx], t=++tok; inn.style.transition="none"; card.classList.remove("flip"); void inn.offsetWidth; inn.style.transition="";   // 即刻返正面，唔會閃到下一個字
  $("fcZi").textContent=d.c; $("fcZi").className=!en&&d.c.length>1?"two":""; $("fcCi").textContent=d.w||""; fitZi(); const im=new Image(); im.alt=d.c; im.draggable=false;
  const put=e=>{ if(t===tok) $("fcPic").replaceChildren(e); }; im.onload=()=>put(im); im.onerror=()=>{ const e=document.createElement("div"); e.className="fcEmo"; e.textContent=d.e; put(e); }; im.src=src(idx); if(im.complete&&im.naturalWidth) put(im);
  document.querySelector(".fcTap").style.display=idx<2?"":"none"; scenery(); nav(); speak(nameOf(d));
}
async function fwd(){
  if(busy) return;
  if(!flipped()){ card.classList.add("flip"); girl("win",1100); nav(); return; }
  const last=idx===DECK.length-1, g=setOf(idx);
  if((last||idx%SET===SET-1)&&!done.has(g)){ busy=true; await quiz(g); busy=false; }
  if(last){ KidFun.banner(en?"All done!":"全部識晒！",1600); KidFun.confetti(60); girl("win",2600); done.clear(); idx=0; await wait(1500); } else idx++;
  render();
}
function back(){ if(busy) return; if(flipped()){ card.classList.remove("flip"); speak(nameOf(DECK[idx])); nav(); } else if(idx>0){ idx--; render(); } }

/* 小測驗：兩題，聽住個字揀圖；揀錯會講返嗰幅圖係咩，再試 */
const mix=a=>{ a=a.slice(); for(let i=a.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; } return a; };
async function quiz(g){
  const all=DECK.map((_,i)=>i), mine=all.filter(i=>setOf(i)===g), pool=mine.length>2?mine:all.slice(-SET);
  $("fcQuiz").classList.add("show"); girl("idle");
  for(const q of mix(mine).slice(0,2)) await ask(q, mix([q,...mix(pool.filter(i=>i!==q)).slice(0,NOPT-1)]));
  $("fcQuiz").classList.remove("show"); done.add(g);
  while(resting()) await wait(500);   // 抖緊就等抖完先派貼紙
  KidFun.played(); if(done.size%2===0) await KidFun.award(HOME,en?{lang:"en"}:undefined); else { KidFun.banner(en?"Great!":"叻叻！",1200); await wait(900); }
  girls();   // 啱啱解鎖新衫就即刻換
}
function ask(q,opts){ return new Promise(res=>{
  const c=DECK[q].c, nm=nameOf(DECK[q]), say=()=>speak(en?`Find: ${c}.`:`邊幅圖係，${nm}？`); let ok=false; $("fcQZi").textContent=c; $("fcQZi").className=!en&&c.length>1?"two":""; fitZi(); $("fcQZi").onclick=()=>{ if(!ok) say(); };
  $("fcOpts").innerHTML=opts.map((o,i)=>`<button data-o="${o}" aria-label="第 ${i+1} 幅圖"><img src="${src(o)}" alt="" draggable="false"></button>`).join(""); say();
  $("fcOpts").onclick=async e=>{ const b=e.target.closest("button"); if(!b||ok||b.classList.contains("no")) return; const o=+b.dataset.o;
    if(o!==q){ b.classList.add("no"); girl("hurt",1200); KidFun.jingle([300,240],.12); speak(en?`${DECK[o].c}. No. Find: ${c}.`:`呢個係，${DECK[o].w||DECK[o].c}。邊幅係，${DECK[q].w||c}？`); return; }
    ok=true; b.classList.add("ok"); girl("win",1700); KidFun.jingle([523,659,784,1047],.08); KidFun.confetti(20); speak(en?`Yes! ${c}!`:"啱喇！"+c); await wait(1700); res(); };
}); }

/* 撳、撥、鍵盤 */
let sx=0, sy=0, swiped=false;
card.addEventListener("click",()=>{ if(!swiped) fwd(); }); $("fcSay").addEventListener("click",e=>{ e.stopPropagation(); speak(nameOf(DECK[idx])); });
card.addEventListener("pointerdown",e=>{ sx=e.clientX; sy=e.clientY; });
card.addEventListener("pointerup",e=>{ const dx=e.clientX-sx, dy=e.clientY-sy; if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)){ swiped=true; setTimeout(()=>swiped=false,450); dx>0?back():fwd(); } });
$("fcPrev").addEventListener("click",back); $("fcNext").addEventListener("click",()=>fwd());
addEventListener("keydown",e=>{ if(e.target.closest&&e.target.closest("button,a")&&e.key===" ") return; if(e.key==="ArrowLeft"){ e.preventDefault(); back(); } else if(["ArrowRight"," ","ArrowDown"].includes(e.key)){ e.preventDefault(); fwd(); } });

/* ===== 護眼時間限制（全平台共用 wg_playMs／wg_restUntil／wg_lastActive）：玩 10 分鐘抖 10 分鐘；第一下撳先開始計 ===== */
const LIMIT=10*60*1000, GRACE=20*1000, get=k=>{ try{ return Number(localStorage.getItem(k))||0; }catch(e){ return 0; } }, put=(k,v)=>{ try{ localStorage.setItem(k,String(v)); }catch(e){} };
let playMs=get("wg_playMs"), restUntil=get("wg_restUntil"), lastTick=0, engaged=false;
const fmtTime=ms=>{ const s=Math.max(0,Math.ceil(ms/1000)); return String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0"); };
function resetIdle(){ const a=get("wg_lastActive"); if(restUntil<=Date.now()&&playMs>0&&a&&Date.now()-a>=LIMIT){ playMs=0; put("wg_playMs",0); } }
function enterRest(){ $("restScreen").classList.add("show"); $("restTimer").textContent=fmtTime(restUntil-Date.now()); speak("玩咗好耐喇，抖一抖，合埋眼休息吓，等陣再玩啦",true,true); }
function endRest(){ $("restScreen").classList.remove("show"); playMs=0; restUntil=0; lastTick=0; engaged=false; put("wg_playMs",0); try{ localStorage.removeItem("wg_restUntil"); }catch(e){}
  if($("fcQuiz").classList.contains("show")) $("fcQZi").click(); else if(!busy) render(); }   // 返去啱啱嗰張卡／嗰條題
function timeTick(){ const now=Date.now();
  if(restUntil>now){ if(!resting()) enterRest(); $("restTimer").textContent=fmtTime(restUntil-now); return; }
  if(resting()){ endRest(); return; }
  if(engaged&&document.visibilityState==="visible"){ if(lastTick) playMs+=now-lastTick; lastTick=now; put("wg_playMs",playMs); put("wg_lastActive",now);
    if(playMs>=LIMIT&&!(busy&&playMs<LIMIT+GRACE)){ restUntil=now+LIMIT; put("wg_restUntil",restUntil); enterRest(); } }   // 測驗／開禮物途中畀多 20 秒做完
  else lastTick=now; }
setInterval(timeTick,1000);
document.addEventListener("visibilitychange",()=>{ lastTick=0; if(document.visibilityState==="visible") resetIdle(); });
["pointerdown","keydown"].forEach(t=>addEventListener(t,e=>{ if(resting()){ if(t==="keydown"){ e.preventDefault(); e.stopImmediatePropagation(); } } else engaged=true; },true));
resetIdle(); if(restUntil>Date.now()) enterRest();
girls(); render();
})();
