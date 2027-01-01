/* 我的房間：超市買咗嘅嘢會擺喺女仔間房。拖嚟拖去、撳一撳講名、拖畀女仔食／玩、熄燈瞓覺、換牆色。
   其他遊戲攞到嘅貼紙都會變成獎品入房（key = p-英文名，直接睇 wg_stickers，唔另外儲）。
   資料 wg_room = {own:[貨品], put:{貨品:[x%,y%]}, wall:n, seen:[睇過嘅獎品]}。要喺 index.html 主程式之後載入（用返 NAME、src、speak、showScreen…） */
"use strict";
(()=>{
const FEED=new Set([...FRUIT,...VEG,...FOOD]), WALLS=[["#ffe3ee","#ffcfe0"],["#d9f0ff","#bfe3fb"],["#e4f7d4","#cdeeb4"],["#fff2c4","#ffe59a"],["#ebe0ff","#d9c8fb"]];
const GIFT=["bear","football"];   // 未買過嘢都有兩件玩具可以玩
let R; try{ R=JSON.parse(localStorage.getItem("wg_room")); }catch(e){}
R=R&&typeof R==="object"?R:{}; const okKey=k=>typeof k==="string"&&Object.prototype.hasOwnProperty.call(NAME,k);
const PRIZE={}; KidFun.PAGES.forEach(p=>{ if(p.id!=="shop") p.items.forEach(([e,zh,en])=>{ PRIZE["p-"+en.toLowerCase().replace(/ /g,"-")]={e,zh,en}; }); });
KidFun.GIFTS.forEach(([k,zh,en])=>{ PRIZE["g-"+k]={g:k,zh,en}; });   // 今日任務嘅禮物（wg_gifts）
const nm=k=>PRIZE[k]?PRIZE[k].zh:NAME[k], pic=k=>PRIZE[k]?`<img src="${PRIZE[k].g?KidFun.giftSrc(PRIZE[k].g):KidFun.stkSrc(PRIZE[k].e)}" alt="" draggable="false">`:img(k), en=k=>PRIZE[k]?PRIZE[k].en:k==="bear"?"teddy bear":k==="car"?"toy car":k==="rain-umbrella"?"umbrella":k.replace("-"," ");
const prizes=()=>{ const o=new Set(KidFun.owned()), g=new Set(KidFun.gifts()); return Object.keys(PRIZE).filter(k=>PRIZE[k].g?g.has(PRIZE[k].g):o.has(PRIZE[k].e)); }, have=()=>[...prizes(),...R.own];
R.own=[...new Set([...GIFT,...(Array.isArray(R.own)?R.own:[])])].filter(okKey);
R.put=Object.fromEntries(Object.entries(R.put||{}).filter(([k,p])=>have().includes(k)&&Array.isArray(p)&&p.length===2&&p.every(Number.isFinite))); R.wall=(R.wall|0)%WALLS.length; R.seen=Array.isArray(R.seen)?R.seen.filter(k=>PRIZE[k]):[];
const save=()=>{ try{ localStorage.setItem("wg_room",JSON.stringify(R)); }catch(e){} };
const fresh=new Set();

const css=document.createElement("style"); css.textContent=`
#roomBtn{ position:absolute; z-index:7; top:1.8vmin; left:50%; transform:translateX(-50%); height:8.5vmin; padding:0 2.6vmin; border:.7vmin solid #fff; border-radius:50vmax; background:linear-gradient(#ffc1dc,#ff7eb0); box-shadow:0 .8vmin 0 #b8407a,0 1.4vmin 2vmin rgba(20,20,70,.3); color:#fff; font:900 4vmin/1 'Baloo 2','Chiron GoRound TC',"PingFang HK",sans-serif; text-shadow:0 .3vmin 0 #b8407a; white-space:nowrap; }
#winBtns{ display:flex; align-items:center; gap:4vmin; } #toRoom{ height:14vmin; padding:0 4vmin; border:1vmin solid #fff; border-radius:50vmax; background:linear-gradient(#ffc1dc,#ff6fa6); box-shadow:0 1.2vmin 0 #b8407a; color:#fff; font:900 5vmin/1 'Baloo 2','Chiron GoRound TC',"PingFang HK",sans-serif; text-shadow:0 .4vmin 0 #b8407a; white-space:nowrap; animation:bob 1.2s ease-in-out infinite; }
#roomScreen{ --w1:#ffe3ee; --w2:#ffcfe0; background:#e9b980; }
#room{ flex:1; min-height:0; width:100%; position:relative; overflow:hidden; background:repeating-linear-gradient(90deg,var(--w1) 0 7vmin,var(--w2) 7vmin 14vmin) 0 0/100% 58% no-repeat,repeating-linear-gradient(90deg,#e6b274 0 15vmin,#d9a263 15vmin 15.5vmin,#eabb80 15.5vmin 31vmin,#d9a263 31vmin 31.5vmin); }
#room::before{ content:""; position:absolute; left:0; right:0; top:58%; height:2.2vmin; margin-top:-2.2vmin; background:#fff; box-shadow:0 .5vmin 0 rgba(120,70,20,.35); }
#rug{ position:absolute; left:50%; top:80%; width:74vmin; height:25vmin; transform:translate(-50%,-50%); border-radius:50%; background:radial-gradient(#fff 0 30%,#ff9fc4 31% 52%,#fff 53% 60%,#8fd0ff 61%); opacity:.85; }
#room .fur{ position:absolute; pointer-events:none; } #rWin{ left:8%; top:15%; height:32%; } #rBed{ right:2%; top:58%; width:48vmin; transform:translateY(-62%); }
#rLamp{ position:absolute; left:50%; top:13%; height:20%; padding:0; border:none; background:none; transform:translateX(-50%); z-index:3; } #rLamp img{ height:100%; display:block; filter:drop-shadow(0 0 3vmin rgba(255,225,90,.9)); }
#rMoon{ position:absolute; left:8%; top:15%; height:32%; aspect-ratio:342/380; display:none; align-items:center; justify-content:center; font-size:9vmin; z-index:51; pointer-events:none; }
#rNight{ position:absolute; inset:0; z-index:50; background:radial-gradient(circle at 50% 78%,rgba(30,34,96,.42),rgba(14,16,58,.76)); opacity:0; pointer-events:none; transition:opacity .5s; }
.night #rNight{ opacity:1; } .night #rMoon{ display:flex; } .night #rLamp img{ filter:grayscale(1) brightness(.75); }
#rGirl{ position:absolute; left:50%; bottom:17%; width:34vmin; height:38vmin; transform:translateX(-50%); border:none; background:none; padding:0; z-index:22; } #rGirl img{ position:absolute; left:50%; bottom:0; height:100%; transform:translateX(-50%); visibility:hidden; pointer-events:none; } #rGirl img.on{ visibility:visible; } #rGirl.want::after{ content:""; position:absolute; inset:-3%; border-radius:50%; box-shadow:0 0 0 1.4vmin rgba(255,111,165,.75); }
#rZz{ position:absolute; inset:0; z-index:52; display:none; pointer-events:none; } #rZz i{ position:absolute; font-style:normal; font-size:5vmin; animation:bob 1.6s ease-in-out infinite; } #rZz i:nth-child(even){ animation-delay:-.8s; } .night #rZz{ display:block; }
.rit{ position:absolute; border:none; background:none; padding:0; width:20vmin; height:20vmin; transform:translate(-50%,-100%); touch-action:none; cursor:grab; } .rit.food{ width:16vmin; height:16vmin; } .rit.big{ width:27vmin; height:27vmin; } .rit::before{ content:""; position:absolute; left:16%; right:16%; bottom:-3%; height:12%; border-radius:50%; background:rgba(90,45,10,.25); } .rit img,.rdrag img,.rt img{ position:relative; display:block; width:100%; height:100%; object-fit:contain; object-position:50% 100%; pointer-events:none; } .rit.hide{ visibility:hidden; }
.rdrag{ position:fixed; z-index:110; width:22vmin; height:22vmin; transform:translate(-50%,-70%) scale(1.1); pointer-events:none; filter:drop-shadow(0 2vmin 1.4vmin rgba(60,30,0,.4)); }
.rHeart{ position:absolute; z-index:60; font-size:7vmin; line-height:1; pointer-events:none; }
#rTop{ position:absolute; z-index:70; right:1.8vmin; top:1.8vmin; display:flex; gap:2vmin; } #rTop button{ width:10.5vmin; height:10.5vmin; border:.7vmin solid #fff; border-radius:50%; background:linear-gradient(#ffe88a,#ffb52e); box-shadow:0 .9vmin 0 #c87a12; font-size:5.4vmin; line-height:1; padding:0; } #rTop button:active{ transform:translateY(.5vmin); }
#rTray{ flex:none; width:100%; height:calc(23vmin + env(safe-area-inset-bottom)); padding:2vmin 2vmin calc(2vmin + env(safe-area-inset-bottom)); display:flex; gap:1.6vmin; overflow-x:auto; overflow-y:hidden; background:linear-gradient(#b8743a,#94551f); border-top:1.2vmin solid #f0c48a; position:relative; z-index:80; -webkit-overflow-scrolling:touch; touch-action:pan-x; scrollbar-width:none; } #rTray::-webkit-scrollbar{ display:none; }
.rt{ flex:none; width:17.6vmin; height:17.6vmin; border:.6vmin solid #fff; border-radius:3vmin; background:#fff4da; padding:1.4vmin; position:relative; touch-action:pan-x; } .rt.new::after{ content:"NEW"; position:absolute; right:-1vmin; top:-1.2vmin; background:#ff4f7f; color:#fff; font:800 3vmin/1.5 'Baloo 2',sans-serif; border-radius:50vmax; padding:0 1.4vmin; }
#rEmpty{ margin:auto; color:#fff; font-size:5vmin; font-weight:900; white-space:nowrap; } #rHand{ position:absolute; z-index:85; left:9vmin; bottom:6vmin; font-size:9vmin; pointer-events:none; animation:tapHand 1s ease-in-out infinite; }
@media (max-aspect-ratio:1/1){ #rWin,#rMoon{ height:24%; top:13%; } #rLamp{ height:13%; top:12%; } #rBed{ width:52vmin; } #rGirl{ width:42vmin; height:47vmin; bottom:14%; } .rit{ width:24vmin; height:24vmin; } .rit.food{ width:20vmin; height:20vmin; } .rit.big{ width:31vmin; height:31vmin; } #rug{ width:92vmin; height:34vmin; } }
@media (prefers-reduced-motion:reduce){ #toRoom,#rZz i,#rHand{ animation:none; } }`;
document.head.appendChild(css);
const A="/assets/art/3d/";
$("restScreen").insertAdjacentHTML("beforebegin",`<div id="roomScreen" class="screen"><div id="room">
<img class="fur" id="rWin" src="${A}w-window.webp?v=2" alt=""><div id="rMoon">🌙</div><div id="rug"></div><img class="fur" id="rBed" src="${A}w-bed.webp?v=2" alt="">
<button id="rLamp" aria-label="開燈熄燈"><img src="${A}w-lamp.webp?v=2" alt=""></button><button id="rGirl" aria-label="女仔"></button><div id="rItems"></div><div id="rNight"></div><div id="rZz"><i style="left:34%;top:9%">⭐</i><i style="left:63%;top:20%">✨</i><i style="left:74%;top:8%">⭐</i><i style="left:40%;top:30%">✨</i></div>
<div id="rTop"><button id="rFit" aria-label="換衫">👗</button><button id="rWall" aria-label="換牆色">🎨</button><button id="rShop" aria-label="去買嘢">🛒</button></div></div><div id="rTray"></div></div>`);
const room=$("room"), tray=$("rTray"), box=$("rItems"), scr=$("roomScreen");

/* 女仔 */
let gt=0; $("rGirl").innerHTML=["idle","win"].map((p,i)=>`<img class="${i?"":"on"}" data-p="${p}" src="${A}n-cover-${p}-0.webp?v=1" alt="">`).join("");
$("rGirl").querySelectorAll("img").forEach(i=>KidFun.dress(i,"3d/n-cover-"+i.dataset.p+"-0"));   // 衣櫃一換衫，呢度即刻跟住換
function pose(p,ms){ clearTimeout(gt); $("rGirl").querySelectorAll("img").forEach(i=>i.classList.toggle("on",i.dataset.p===p)); if(ms) gt=setTimeout(()=>pose("idle"),ms); }
function hearts(e,n){ for(let i=0;i<n;i++){ const h=document.createElement("div"); h.className="rHeart"; h.textContent=e; h.style.cssText=`left:${50+rand(-8,8)}%;bottom:${46+rand(-4,4)}%`; room.appendChild(h); h.animate([{transform:"translateY(0) scale(.5)",opacity:1},{transform:`translate(${rand(-9,9)}vmin,-24vmin) scale(1.2)`,opacity:0}],{duration:1100+i*120,easing:"ease-out",fill:"forwards"}); setTimeout(()=>h.remove(),1300+i*120); } }

/* 畫面 */
const place=(b,[x,y])=>{ b.style.left=x+"%"; b.style.top=y+"%"; b.style.zIndex=Math.round(y>83?y-60:Math.max(1,y-62)); };   // 企得越前，越遮住後面（女仔 = 22）
function draw(){
  scr.style.setProperty("--w1",WALLS[R.wall][0]); scr.style.setProperty("--w2",WALLS[R.wall][1]);
  box.replaceChildren(...Object.entries(R.put).map(([k,p])=>{ const b=document.createElement("button"); b.className="rit"+(FEED.has(k)?" food":BIG.has(k)?" big":""); b.dataset.k=k; b.setAttribute("aria-label",nm(k)); b.innerHTML=pic(k); place(b,p); return b; })); drawTray();
}
function drawTray(){
  const sx=tray.scrollLeft, left=have().filter(k=>!R.put[k]).sort((a,b)=>fresh.has(b)-fresh.has(a));
  tray.innerHTML=left.map(k=>`<button class="rt${fresh.has(k)?" new":""}" data-k="${k}" aria-label="擺${nm(k)}">${pic(k)}</button>`).join("")||`<div id="rEmpty">🎁 去玩遊戲攞多啲獎品！</div>`; tray.scrollLeft=sx;
  const h=$("rHand"); if(h) h.remove(); if(!Object.keys(R.put).length) scr.insertAdjacentHTML("beforeend",'<div id="rHand">👆</div>');
}
const boxOf=k=>box.querySelector(`[data-k="${k}"]`);
const P=a=>new Set(a.split(" ").map(x=>"p-"+x)), BIG=P("castle ferris-wheel elephant giraffe whale dinosaur t-rex dragon rocket"),
  FLY=P("rocket helicopter flying-saucer balloon dragon satellite comet"), DRIVE=new Set([...P("fire-engine police-car tractor sailing-boat moon-car"),"car"]), SPIN=new Set([...P("ferris-wheel basketball football star medal crystal-ball diamond magic-wand planet earth screwdriver spanner"),"football"]), TUNE={"p-guitar":[330,392,494,659],"p-drum":[110,110,165,110],"p-trumpet":[523,659,784,1047]};
["school","house","rainbow","bath","tram","steam-train","bicycle"].forEach(k=>BIG.add("g-"+k)); ["plane","kite","butterfly","bird","owl"].forEach(k=>FLY.add("g-"+k)); ["steam-train","bicycle","tram","snail"].forEach(k=>DRIVE.add("g-"+k)); ["top-hat","blocks"].forEach(k=>SPIN.add("g-"+k)); TUNE["g-telephone"]=[988,784,988,784,988,784];
const calm=matchMedia("(prefers-reduced-motion:reduce)").matches;
function hopItem(k,tap){   // 擺低 = 彈一彈；撳 = 每樣有自己嘅把戲（飛、開車、轉、奏樂）
  const b=boxOf(k); if(!b) return; const i=b.firstElementChild; i.getAnimations().forEach(a=>a.cancel());
  if(tap&&TUNE[k]) KidFun.jingle(TUNE[k],.16,k==="p-trumpet"?"square":"triangle",.16);
  if(tap&&!calm&&FLY.has(k)){ b.style.zIndex=48; i.animate([{transform:"none"},{transform:"translateY(4%) scale(1.05,.92)",offset:.12},{transform:"translate(10%,-190%) rotate(8deg)",offset:.5},{transform:"translate(-8%,-120%) rotate(-6deg)",offset:.75},{transform:"none"}],{duration:2200,easing:"ease-in-out"}).onfinish=()=>{ if(R.put[k]) place(b,R.put[k]); }; return; }
  if(tap&&!calm&&DRIVE.has(k)){ const d=(R.put[k]||[0])[0]>50?-1:1; i.animate([{transform:"none"},{transform:`translateX(${-14*d}%)`,offset:.15},{transform:`translateX(${170*d}%) rotate(${2*d}deg)`,offset:.6},{transform:"none"}],{duration:1900,easing:"ease-in-out"}); return; }
  if(tap&&!calm&&SPIN.has(k)){ i.animate([{transform:"none"},{transform:"translateY(-22%) rotate(200deg)",offset:.5},{transform:"rotate(360deg)"}],{duration:1000,easing:"ease-in-out"}); return; }
  i.animate([{transform:"none"},{transform:"translateY(-22%) scale(.95,1.06)",offset:.4},{transform:"scale(1.08,.9)",offset:.75},{transform:"none"}],{duration:520,easing:"ease-out"});
}
const LOW=[[14,95],[86,95],[30,97],[70,97],[12,78],[34,76],[88,82],[66,78],[22,88],[78,88]];
const MAX=16;   // 太多嘢會迫爆間房
function full(k){ if(R.put[k]||Object.keys(R.put).length<MAX) return false; oops(); speak("間房好滿喇，拖返啲落個架先啦"); return true; }
function putDown(k,p){ R.put[k]=p; fresh.delete(k); save(); draw(); hopItem(k); clink(); }
function autoPut(k){ if(full(k)) return; const used=Object.values(R.put), far=q=>Math.min(200,...used.map(u=>Math.hypot(u[0]-q[0],(u[1]-q[1])*1.6))); putDown(k,[...LOW].sort((a,b)=>far(b)-far(a))[0].map((v,i)=>v+(used.length>8?rand(-5,i?0:5):0))); speak(nm(k)); }

/* 畀女仔：食得就食，其他就抱一抱（件嘢會返去原位，唔會冇咗） */
function give(k){
  pose("win",1700); KidFun.jingle([659,784,988,1319],.08);
  if(FEED.has(k)){ hearts("😋",1); hearts("💛",3); speak(`好好食呀！多謝你嘅${nm(k)}`); } else { hearts("💖",4); speak(`多謝！我好鍾意${nm(k)}`); }
  const b=boxOf(k); if(b){ b.classList.add("hide"); setTimeout(()=>{ if(b.isConnected){ b.classList.remove("hide"); hopItem(k); } },1500); }
}

/* 拖放：由房入面或者下面個架開始都得；冇郁過就當撳一下 */
let d=null, lang={};
const inside=(r,x,y)=>x>r.left&&x<r.right&&y>r.top&&y<r.bottom;
function down(e){
  const b=e.target.closest(".rit,.rt"); if(!b||d||resting()) return;
  d={ id:e.pointerId, k:b.dataset.k, b, tray:b.classList.contains("rt"), x:e.clientX, y:e.clientY, g:null }; if(!d.tray) e.preventDefault();
}
function move(e){
  if(!d||e.pointerId!==d.id) return; const dx=e.clientX-d.x, dy=e.clientY-d.y;
  if(!d.g){ if(Math.hypot(dx,dy)<8) return; if(d.tray&&Math.abs(dx)>Math.abs(dy)){ if(e.pointerType!=="mouse"){ d=null; return; } if(dy>-12) return; }   // 架上打橫撥 = 捲動
    if(resting()){ d=null; return; }
    d.g=document.createElement("div"); d.g.className="rdrag"; d.g.innerHTML=pic(d.k); document.body.appendChild(d.g); d.b.classList.add("hide"); d.b.style.opacity=d.tray?".3":""; const h=$("rHand"); if(h) h.remove(); }
  d.g.style.left=e.clientX+"px"; d.g.style.top=e.clientY+"px"; $("rGirl").classList.toggle("want",inside($("rGirl").getBoundingClientRect(),e.clientX,e.clientY));
}
function up(e){
  if(!d||e.pointerId!==d.id) return; const c=d; d=null; $("rGirl").classList.remove("want"); if(c.g) c.g.remove(); c.b.classList.remove("hide"); c.b.style.opacity="";
  if(resting()) return; const cancel=e.type==="pointercancel";
  if(!c.g){ if(cancel) return; if(c.tray) autoPut(c.k); else { hopItem(c.k,1); if(!TUNE[c.k]) clink(); const n=lang[c.k]=(lang[c.k]||0)+1; n%2?speak(nm(c.k)):KidFun.say(en(c.k),"en"); } return; }   // 撳一下中文，再撳英文
  if(cancel) return;
  const r=room.getBoundingClientRect(); if(e.clientY<=r.bottom&&full(c.k)) return;
  if(inside($("rGirl").getBoundingClientRect(),e.clientX,e.clientY)){ if(c.tray) putDown(c.k,LOW[rand(0,3)].slice()); give(c.k); return; }
  if(e.clientY>r.bottom){ if(!c.tray){ delete R.put[c.k]; save(); draw(); clink(); } return; }
  const x=(e.clientX-r.left)/r.width*100, y=(e.clientY-r.top)/r.height*100+7;
  putDown(c.k,[Math.min(93,Math.max(7,x)),Math.min(98,Math.max(66,y))]); speak(nm(c.k));   // 一定企喺地下
}
scr.addEventListener("pointerdown",down); addEventListener("pointermove",move); addEventListener("pointerup",up); addEventListener("pointercancel",up);
tray.addEventListener("keydown",e=>{ const b=e.target.closest(".rt"); if(b&&(e.key==="Enter"||e.key===" ")&&!resting()){ e.preventDefault(); autoPut(b.dataset.k); } });

const HELLO=["哈哈，好癢呀！","一齊玩啦！","我好鍾意呢間房！","你好呀！","可唔可以畀啲嘢我食呀？"]; let hi=0;
$("rGirl").addEventListener("click",()=>{ if(resting()) return; if(scr.classList.contains("night")){ speak("殊，夜晚喇，我哋細細聲"); return; } pose("win",1300); hearts("💖",2); KidFun.jingle([784,988],.08); speak(HELLO[hi++%HELLO.length]); });
$("rLamp").addEventListener("click",()=>{ if(resting()) return; const n=scr.classList.toggle("night"); KidFun.jingle(n?[523,392,330]:[523,659,784],.12); speak(n?"晚安！":"早晨！"); if(!n) pose("win",1200); });
$("rFit").addEventListener("click",()=>{ if(!resting()) KidFun.openFits(); });
$("rWall").addEventListener("click",()=>{ if(resting()) return; R.wall=(R.wall+1)%WALLS.length; save(); draw(); clink(); });
$("rShop").addEventListener("click",()=>{ if(!resting()) showScreen("startScreen"); });

function open(){
  if(resting()) return; run++; busy=true; clearTimeout(hintT); engaged=true; lastTick=Date.now(); scr.classList.remove("night"); pose("idle");
  KidFun.PAGES.find(p=>p.id==="shop").items.forEach(([e,,n])=>{ const k=n.replace(/ /g,"-"); if(KidFun.owned().includes(e)&&!R.own.includes(k)){ R.own.push(k); fresh.add(k); } });   // 超市貼紙 = 同名貨品
  prizes().forEach(k=>{ if(!R.seen.includes(k)){ R.seen.push(k); fresh.add(k); } }); save(); draw(); tray.scrollLeft=0; showScreen("roomScreen");
  prompt="歡迎嚟我間房！將啲玩具同獎品擺落嚟啦"; speak(prompt);
}
window.Room={ open, add(ks){ ks.forEach(k=>{ if(okKey(k)&&!R.own.includes(k)){ R.own.push(k); fresh.add(k); } }); save(); } };
$("startScreen").insertAdjacentHTML("beforeend",'<button id="roomBtn">'+KidFun.pic3("w-bear")+' 我的房間</button>'); $("roomBtn").addEventListener("click",open);
const w=document.createElement("div"), again=$("againBtn"); w.id="winBtns"; again.replaceWith(w); w.innerHTML='<button id="toRoom">🧸 擺入房間</button>'; w.prepend(again); $("toRoom").addEventListener("click",open);
if(location.hash==="#room") open();   // 首頁「我的房間」掣
})();
