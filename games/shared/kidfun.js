/* KidFun — 全站遊戲共用嘅「好玩」零件（冇 build step，直接 <script src>）
   貼紙簿 / 背景音樂 / 三連擊 / 關卡地圖 / 場景佈置 / 紙碎同大字
   資料只存喺瀏覽器 localStorage：wg_stickers、wg_music、wg_lv_<game> */
(function(){
"use strict";
const store = {
  get(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } },
  set(k,v){ try{ localStorage.setItem(k,v); }catch(e){} },
};
const calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
const wait = ms => new Promise(r=>setTimeout(r,ms));
const pick = a => a[Math.floor(Math.random()*a.length)];
function mk(cls, html, parent){ const e=document.createElement("div"); e.className=cls; if(html!=null) e.innerHTML=html; if(parent) parent.appendChild(e); return e; }

/* ================= 樣式 ================= */
const css = document.createElement("style");
css.textContent = `
.kfBtn{ border:.6vmin solid #5b4a32; background:#fffef0; border-radius:50%; width:8.5vmin; height:8.5vmin; padding:0;
  font-size:4.2vmin; line-height:1; display:flex; align-items:center; justify-content:center; cursor:pointer; box-shadow:0 .7vmin 0 rgba(0,0,0,.2); }
.kfBtn:active{ transform:translateY(.4vmin); box-shadow:0 .3vmin 0 rgba(0,0,0,.2); }
#kfMusic{ position:fixed; z-index:120; left:1.8vmin; top:12vmin; }
#kfMusic.beside{ left:12vmin; top:1.8vmin; }
#kfMusic.off{ filter:grayscale(1); opacity:.6; }
#kfMusic.off::after{ content:""; position:absolute; width:78%; height:.8vmin; background:#e23b3b; transform:rotate(-45deg); border-radius:1vmin; }
.kfBook{ position:absolute; z-index:7; right:1.8vmin; top:1.8vmin; width:auto; border-radius:50vmax; padding:0 2.4vmin; gap:1vmin;
  font-family:'Baloo 2',"PingFang HK",sans-serif; font-weight:800; color:#5b4a32; font-size:3.8vmin; }

.kfScene{ position:absolute; inset:0; pointer-events:none; overflow:hidden; }
.screen > .kfScene ~ .logo, .screen > .kfScene ~ .stitle, .screen > .kfScene ~ #playBtn, .screen > .kfScene ~ #titleHero, .screen > .kfScene ~ #startHero{ position:relative; z-index:2; }
.kfScene i{ position:absolute; display:block; transform-origin:50% 100%; }
.kfScene i svg{ display:block; height:100%; width:auto; overflow:visible; }
.kfScene i.sway{ animation:kfSway 3.6s ease-in-out infinite; }
.kfScene i.float{ animation:kfFloat 5s ease-in-out infinite; }
.kfScene i.cheer{ animation:kfFloat 1.5s ease-in-out infinite; }
@keyframes kfSway{ 0%,100%{transform:translateX(-50%) rotate(-1.6deg)} 50%{transform:translateX(-50%) rotate(1.6deg)} }
@keyframes kfFloat{ 0%,100%{transform:translateX(-50%) translateY(0)} 50%{transform:translateX(-50%) translateY(-1.6vmin)} }
.kfScene.roll{ width:200%; right:auto; animation:kfRoll 6s linear infinite paused; }
.kfScene.roll.go{ animation-play-state:running; }
@keyframes kfRoll{ to{ transform:translateX(-50%); } }

.kfStreak{ display:inline-flex; gap:.5vmin; align-items:center; background:rgba(40,30,70,.55); border-radius:50vmax; padding:.5vmin 1.2vmin; flex:none; }
.kfStreak b{ font-size:3.4vmin; line-height:1; filter:grayscale(1) brightness(1.4); opacity:.45; transition:all .2s; }
.kfStreak b.on{ filter:none; opacity:1; transform:scale(1.18); }
.kfStreak.full{ animation:kfGlow .5s ease-in-out 3; }
@keyframes kfGlow{ 50%{ transform:scale(1.18); box-shadow:0 0 4vmin #ffd34d; } }

.kfBanner{ position:fixed; z-index:140; left:50%; top:34%; pointer-events:none; white-space:nowrap;
  font-family:'Baloo 2',"PingFang HK","PingFang TC",sans-serif; font-weight:900; font-size:15vmin; color:#fff;
  paint-order:stroke fill; -webkit-text-stroke:1vmin #c0392b; text-shadow:0 1vmin 0 #f59e0b,0 1.6vmin 3vmin rgba(0,0,0,.4); }
.kfFlash{ position:fixed; inset:0; z-index:58; pointer-events:none; background:radial-gradient(circle,rgba(255,245,190,.85),rgba(255,200,60,.35)); }
.kfBit{ position:fixed; z-index:145; pointer-events:none; width:2vmin; height:3vmin; border-radius:.5vmin; top:-5vh; }

.kfMap{ display:flex; gap:1.6vmin; align-items:center; justify-content:center; z-index:3; }
.kfMap button{ position:relative; width:11.5vmin; height:11.5vmin; border-radius:50%; border:.7vmin solid #fff; padding:0; cursor:pointer;
  font-size:5.6vmin; line-height:1; background:#fff7d6; box-shadow:0 .9vmin 0 rgba(0,0,0,.18); }
.kfMap button.now{ border-color:#ff6f91; animation:kfNow 1.1s ease-in-out infinite; }
@keyframes kfNow{ 50%{ transform:scale(1.12); } }
.kfMap button:disabled{ background:#dfe6da; cursor:default; box-shadow:none; font-size:4.6vmin; opacity:.85; }
.kfMap button em{ position:absolute; right:-1vmin; bottom:-1vmin; width:4.4vmin; height:4.4vmin; border-radius:50%; font:800 2.9vmin/4.4vmin 'Baloo 2',sans-serif;
  background:#5fbf3f; color:#fff; }

.kfOver{ position:fixed; inset:0; z-index:150; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:3vmin;
  background:radial-gradient(circle at 50% 42%,#fff6d0 0%,#ffdf8a 48%,#ffb95e 100%); font-family:'Baloo 2',"PingFang HK","PingFang TC",sans-serif; overflow:hidden; }
.kfOver .rays{ position:absolute; left:50%; top:46%; width:200vmax; height:200vmax; margin:-100vmax 0 0 -100vmax;
  background:repeating-conic-gradient(rgba(255,255,255,.4) 0 12deg,transparent 12deg 24deg); animation:kfSpin 26s linear infinite; }
@keyframes kfSpin{ to{ transform:rotate(360deg); } }
.kfOver > *:not(.rays){ position:relative; }
.kfTitle{ font-weight:900; font-size:8vmin; color:#b5521b; text-align:center; }
.kfGift{ font-size:38vmin; line-height:1.1; border:none; background:none; padding:0; cursor:pointer; animation:kfWob .9s ease-in-out infinite; }
@keyframes kfWob{ 0%,100%{transform:rotate(-7deg)} 50%{transform:rotate(7deg) scale(1.06)} }
.kfStk{ line-height:1.15; filter:drop-shadow(.5vmin 0 0 #fff) drop-shadow(-.5vmin 0 0 #fff) drop-shadow(0 .5vmin 0 #fff) drop-shadow(0 -.5vmin 0 #fff) drop-shadow(0 .6vmin .6vmin rgba(0,0,0,.3)); }
.kfOver .kfStk.big{ font-size:36vmin; animation:kfPop .6s cubic-bezier(.34,1.56,.64,1); }
@keyframes kfPop{ from{ transform:scale(0) rotate(-40deg); } }

.kfSheet{ position:fixed; inset:0; z-index:150; background:#fff3cf; overflow-y:auto; -webkit-overflow-scrolling:touch; touch-action:pan-y;
  font-family:'Baloo 2',"PingFang HK","PingFang TC",sans-serif; padding:16px 16px 40px; color:#5b4a32; }
.kfSheet header{ position:static; display:flex; align-items:center; justify-content:space-between; max-width:760px; margin:0 auto 12px; text-align:left; }
.kfSheet h2{ font-size:28px; font-weight:900; }
.kfSheet .kfX{ width:56px; height:56px; border-radius:50%; border:3px solid #5b4a32; background:#fff; font-size:26px; line-height:1; cursor:pointer; color:#5b4a32; padding:0; }
.kfSheet section{ max-width:760px; margin:0 auto 16px; background:#fff; border-radius:22px; padding:14px 16px; box-shadow:0 5px 0 rgba(0,0,0,.08); }
.kfSheet h3{ font-size:19px; font-weight:800; margin-bottom:8px; display:flex; justify-content:space-between; }
.kfGrid{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }
@media(min-width:620px){ .kfGrid{ grid-template-columns:repeat(8,1fr); } }
.kfGrid button{ aspect-ratio:1/1; border:none; border-radius:16px; background:#f4ecd6; font-size:clamp(34px,9vw,46px); line-height:1; padding:0; cursor:pointer; }
.kfGrid button:disabled{ cursor:default; } .kfGrid button:disabled span{ filter:brightness(0); opacity:.13; }
.kfGrid button:not(:disabled):active{ transform:scale(1.15) rotate(6deg); }
/* 封面式開始畫面 */
.screen.kfCover{ background-position:center bottom !important; background-size:cover !important; background-repeat:no-repeat !important; justify-content:center; gap:2.4vmin !important; padding-top:13vmin; }
.kfCover > #titleHero, .kfCover > #startHero{ display:none !important; }
.kfCover .kfLogo{ display:block; width:min(92vmin,900px); height:auto; animation:kfLogoIn .7s cubic-bezier(.34,1.56,.64,1) both; }
@keyframes kfLogoIn{ from{ transform:scale(.6); } }
.kfCover .logo, .kfCover .stitle{ text-shadow:none; line-height:0; }
.kfStage{ position:relative; display:flex; align-items:flex-end; justify-content:center; gap:4vmin; width:100%; }
.kfStage img{ height:36vmin; width:auto; max-width:36vmin; object-fit:contain; object-position:50% 100%; animation:kfBob 2.4s ease-in-out infinite; }
.kfStage img:last-child{ animation-delay:-1.2s; }
@keyframes kfBob{ 50%{ transform:translateY(-1.6vmin); } }
.kfStage.wide{ flex-direction:column; align-items:center; gap:2vmin; } .kfStage.wide img{ height:auto; width:min(68vmin,640px); max-width:none; }
.screen.kfCover #playBtn{ flex:none; width:21vmin; height:21vmin; margin-bottom:6vmin; color:transparent; font-size:0; padding:0; position:relative; border:1.1vmin solid #fff;
  background:linear-gradient(#ffee95 0,#ffd23f 48%,#ffb81f 52%,#ff9d0a 100%); box-shadow:0 1.4vmin 0 #c26a00,0 2.6vmin 4vmin rgba(20,20,70,.4); }
.kfStage.wide #playBtn{ margin-bottom:1.6vmin; width:19vmin; height:19vmin; }
#playBtn::before{ content:""; position:absolute; left:54%; top:50%; transform:translate(-50%,-50%); border-left:7.4vmin solid #7a3b00; border-top:4.8vmin solid transparent; border-bottom:4.8vmin solid transparent; }
.kfMap button:not(:disabled){ background:linear-gradient(#fff,#ffeeb0); box-shadow:0 .9vmin 0 rgba(20,20,70,.35); }

/* 答案掣：立體糖果感 */
#choices .choice{ position:relative; border:.9vmin solid #fff; box-shadow:0 1.2vmin 0 var(--e,rgba(0,0,0,.2)),0 1.8vmin 2.4vmin rgba(40,30,80,.18); }
#choices .choice:nth-child(1){ background:linear-gradient(#fff0f2,#ffc2cb); --e:#e58b9a; } #choices .choice:nth-child(2){ background:linear-gradient(#eef7ff,#b5dcff); --e:#7fb4e6; }
#choices .choice:nth-child(3){ background:linear-gradient(#f1fdec,#bdeeae); --e:#84c572; } #choices .choice:nth-child(4){ background:linear-gradient(#fffaea,#ffdf95); --e:#e0b24e; }
#choices .choice:active{ box-shadow:0 .4vmin 0 var(--e); }
#choices .choice.right, #choices .choice.hint{ --e:#1c8a40; background:linear-gradient(#6fe68f,#2fbf5b) !important; } #choices .choice.wrong{ --e:#6d7278; }
#choices{ background:linear-gradient(#fff9ea,#ffeec6) !important; }

/* 遊戲場景：加返光影，唔好咁平 */
.kfLight{ position:absolute; inset:0; pointer-events:none; background:radial-gradient(90% 70% at 50% 0%,rgba(255,255,255,.5),rgba(255,255,255,0) 60%),linear-gradient(rgba(20,20,80,0) 55%,rgba(20,20,80,.16)); }
.kfScene i{ filter:drop-shadow(0 .5vmin .5vmin rgba(20,30,70,.22)); } .kfScene.roll i{ filter:none; }
@media (prefers-reduced-motion: reduce){ .kfLogo, .kfStage img{ animation:none !important; } .kfScene i, .kfOver .rays, .kfGift, .kfMap button{ animation:none !important; } .kfScene i{ transform:translateX(-50%); } }
`;
document.head.appendChild(css);

/* ================= 語音（貼紙名用；遊戲本身用返自己嘅 speak）================= */
function say(text, lang){
  if(!("speechSynthesis" in window)) return;
  const vs=speechSynthesis.getVoices();
  const v = lang==="en" ? (vs.find(v=>/en[-_]GB/i.test(v.lang))||vs.find(v=>/^en/i.test(v.lang)))
    : (vs.find(v=>/zh[-_]HK|yue/i.test(v.lang))||vs.find(v=>/zh[-_]TW/i.test(v.lang))||vs.find(v=>/^zh/i.test(v.lang)));
  speechSynthesis.cancel();
  const u=new SpeechSynthesisUtterance(text); u.lang = lang==="en"?"en-GB":"zh-HK"; u.rate=.82; u.pitch=1.1; if(v) u.voice=v;
  speechSynthesis.speak(u);
}

/* ================= 音效 + 背景音樂（原創小調，WebAudio 即時奏）================= */
let ctx=null, musicGain=null, song=null, step=0, nextT=0, timer=null;
function audio(){
  if(!ctx){ try{ ctx=new (window.AudioContext||window.webkitAudioContext)(); musicGain=ctx.createGain(); musicGain.gain.value=1; musicGain.connect(ctx.destination); }catch(e){ return null; } }
  if(ctx.state==="suspended") ctx.resume();
  return ctx;
}
function note(freq, t, dur, type, vol, out){
  const o=ctx.createOscillator(), g=ctx.createGain(); o.type=type; o.frequency.value=freq;
  g.gain.setValueAtTime(.0001,t); g.gain.linearRampToValueAtTime(vol,t+.015); g.gain.exponentialRampToValueAtTime(.0001,t+dur);
  o.connect(g).connect(out||ctx.destination); o.start(t); o.stop(t+dur+.03);
}
function jingle(notes, gap, type, vol){ if(!audio()) return; notes.forEach((f,i)=>note(f,ctx.currentTime+i*gap,.22,type||"triangle",vol||.2)); }
const hz = m => 440*Math.pow(2,(m-69)/12);
// 每格 = 八分音符；bass 每 4 格一個
const SONGS = {
  literacy:{ bpm:112, mel:[67,0,71,72,74,0,71,0,72,71,69,71,67,0,0,0, 69,0,72,74,76,0,72,0,74,72,71,69,67,0,0,0], bass:[43,50,48,43,45,48,50,43] },
  math:    { bpm:126, mel:[72,72,0,76,0,72,79,0,77,0,74,0,71,0,0,0, 72,72,0,76,0,79,84,0,81,79,77,74,72,0,0,0], bass:[48,48,53,43,48,45,53,48] },
  english: { bpm:120, mel:[69,0,72,69,74,0,72,69,67,0,69,72,69,0,0,0, 76,0,74,72,74,0,72,69,67,69,72,67,69,0,0,0], bass:[45,45,43,45,45,50,43,45] },
  castle:  { bpm:108, mel:[65,0,69,72,0,72,74,72,70,0,67,0,69,0,0,0, 72,0,70,69,0,67,69,70,67,0,64,0,65,0,0,0], bass:[41,45,46,41,45,41,48,41] },
  train:   { bpm:116, mel:[60,64,67,64,72,0,67,0,65,69,72,69,67,0,0,0, 60,64,67,64,74,0,72,0,71,67,69,71,72,0,0,0], bass:[48,48,41,43,48,50,43,48] },
};
const musicOn = () => store.get("wg_music")!=="0";
function resting(){ const r=document.getElementById("restScreen"); return r && r.classList.contains("show"); }
function musicTick(){
  if(!ctx || !song) return;
  const quiet = !musicOn() || document.hidden || resting();
  const talking = "speechSynthesis" in window && speechSynthesis.speaking;
  // 有人講嘢就細聲，唔好遮住讀音
  musicGain.gain.setTargetAtTime(quiet?0:(talking?.22:1), ctx.currentTime, .12);
  if(quiet){ nextT=0; return; }
  const beat=30/song.bpm;
  if(nextT<ctx.currentTime) nextT=ctx.currentTime+.06;
  while(nextT<ctx.currentTime+.35){
    const m=song.mel[step%song.mel.length]; if(m) note(hz(m),nextT,beat*1.7,"triangle",.045,musicGain);
    if(step%4===0) note(hz(song.bass[(step/4)%song.bass.length]),nextT,beat*3.4,"sine",.075,musicGain);
    if(step%4===2) note(hz(song.bass[Math.floor(step/4)%song.bass.length]+19),nextT,beat*1.2,"sine",.022,musicGain);
    step=(step+1)%song.mel.length; nextT+=beat;
  }
}
function music(id, opt){
  const b=document.createElement("button"); b.id="kfMusic"; b.className="kfBtn"+(opt&&opt.beside?" beside":""); b.textContent="🎵"; b.setAttribute("aria-label","音樂開關");
  const paint=()=>{ b.classList.toggle("off",!musicOn()); b.setAttribute("aria-pressed",String(musicOn())); };
  b.addEventListener("click",()=>{ store.set("wg_music",musicOn()?"0":"1"); paint(); start(); });
  paint(); document.body.appendChild(b);
  function start(){ if(!audio()) return; song=SONGS[id]; if(!timer) timer=setInterval(musicTick,100); }
  // iOS 要用家掂過畫面先出到聲
  ["pointerup","touchend","click"].forEach(ev=>document.addEventListener(ev,start,{passive:true}));
}

/* ================= 大字、閃光、紙碎 ================= */
function banner(text, ms){
  const e=mk("kfBanner","",document.body); e.textContent=text; ms=ms||1000;
  // 太長就縮細，直度手機都唔會出界
  const max=innerWidth*.92, w=e.offsetWidth; const s=Math.min(1,max/w);
  e.animate([{transform:`translate(-50%,-50%) scale(0) rotate(-12deg)`},{transform:`translate(-50%,-50%) scale(${1.15*s}) rotate(-5deg)`,offset:.22},
    {transform:`translate(-50%,-50%) scale(${s}) rotate(-5deg)`,offset:.75,opacity:1},{transform:`translate(-50%,-90%) scale(${s}) rotate(-5deg)`,opacity:0}],{duration:ms,fill:"forwards"});
  setTimeout(()=>e.remove(),ms+60);
}
function flash(){ if(calm) return; const e=mk("kfFlash","",document.body); e.animate([{opacity:0},{opacity:.8,offset:.2},{opacity:0}],{duration:450,fill:"forwards"}); setTimeout(()=>e.remove(),500); }
function shake(el){ if(calm||!el) return; el.animate([{transform:"translate(0,0)"},{transform:"translate(-1.6vmin,.8vmin)"},{transform:"translate(1.6vmin,-.8vmin)"},{transform:"translate(-1vmin,-.6vmin)"},{transform:"translate(0,0)"}],{duration:380}); }
function confetti(n){
  const col=["#ff5d73","#ffd34d","#5fbf3f","#4fb0e8","#c58cf0","#ff9d57"];
  for(let i=0;i<(calm?8:n||40);i++){
    const e=mk("kfBit","",document.body), ms=1700+Math.random()*1500, delay=Math.random()*400; e.style.left=Math.random()*100+"vw"; e.style.background=pick(col);
    e.animate([{transform:"translate(0,0) rotate(0)"},{transform:`translate(${Math.random()*30-15}vw,115vh) rotate(${600*(Math.random()-.5)*2}deg)`}],{duration:ms,delay,easing:"ease-in",fill:"forwards"});
    setTimeout(()=>e.remove(),ms+delay+60);
  }
}
/* 撳怪獸會怕癢 */
function tickle(box){
  box.style.cursor="pointer";
  box.addEventListener("click",()=>{ const s=box.querySelector("svg"); if(!s||s._tk) return; s._tk=true;
    jingle([880,1175,988,1319],.06,"sine",.12);
    s.animate([{transform:"scale(1) rotate(0)"},{transform:"scale(1.12,.9) rotate(-7deg)"},{transform:"scale(.92,1.1) rotate(7deg)"},{transform:"scale(1.08,.94) rotate(-5deg)"},{transform:"scale(1) rotate(0)"}],{duration:520});
    setTimeout(()=>{ s._tk=false; },540); });
}

/* ================= 三連擊計 ================= */
function streak(parent, before){
  const el=document.createElement("span"); el.className="kfStreak"; el.innerHTML="<b>⚡</b><b>⚡</b><b>⚡</b>"; parent.insertBefore(el,before||null);
  let n=0; const paint=()=>el.querySelectorAll("b").forEach((b,i)=>b.classList.toggle("on",i<n));
  return { el,
    hit(){ n++; paint(); if(n<3) return false; el.classList.remove("full"); void el.offsetWidth; el.classList.add("full"); setTimeout(()=>{ if(n>=3){ n=0; paint(); } },900); jingle([523,784,1047,1568],.07,"square",.09); return true; },
    miss(){ n=0; paint(); } };
}

/* ================= 關卡地圖（記住去到邊關）================= */
const lvKey = id => "wg_lv_"+id;
const reached = id => Math.max(0,parseInt(store.get(lvKey(id)),10)||0);
function reach(id,i){ if(i>reached(id)) store.set(lvKey(id),String(i)); }
function levelMap(parent, before, o){
  const el=mk("kfMap"); parent.insertBefore(el,before||null);
  function draw(){
    const max=Math.min(reached(o.id),o.icons.length-1); el.innerHTML="";
    o.icons.forEach((ic,i)=>{ const b=document.createElement("button"); const open=i<=max;
      b.disabled=!open; b.innerHTML=open?`${ic}<em>${i+1}</em>`:"🔒"; b.setAttribute("aria-label",(o.label||"第")+(i+1)); if(i===max) b.className="now";
      b.addEventListener("click",()=>o.pick(i)); el.appendChild(b); });
  }
  draw(); return { draw, current:()=>Math.min(reached(o.id),o.icons.length-1) };
}

/* ================= 封面式開始畫面 =================
   screen 入面：標題圖 → 左角色 + 開始掣 + 右角色 → 關卡地圖 */
function cover(screen, o){
  const A="/assets/art/", q=".webp?v=20261228";
  screen.classList.add("kfCover"); screen.style.backgroundImage=`url(${A}bg-${o.id}${q})`;
  const t=screen.querySelector(".logo,.stitle"), name=t.textContent.trim();
  t.innerHTML=`<img class="kfLogo" src="${A}logo-${o.id}${q}" alt="${name}">`;
  const st=mk("kfStage"+(o.wide?" wide":"")), btn=document.getElementById("playBtn"), im=n=>{ const e=new Image(); e.src=A+"spr-"+n+q; e.alt=""; return e; };
  t.insertAdjacentElement("afterend",st);
  if(o.wide){ st.append(im(o.wide),btn); } else st.append(im(o.left),btn,im(o.right));
  const map=screen.querySelector(".kfMap"); if(map) st.insertAdjacentElement("afterend",map);
}

/* ================= 場景佈置（自畫 SVG）================= */
const S=(w,h,b)=>`<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">${b}</svg>`;
const PROP = {
  tree:S(80,110,`<rect x="34" y="66" width="12" height="44" rx="4" fill="#9a6a3c"/><circle cx="24" cy="50" r="21" fill="#4fa047"/><circle cx="56" cy="50" r="21" fill="#459340"/><circle cx="40" cy="30" r="26" fill="#62b556"/><circle cx="31" cy="22" r="9" fill="#86d077" opacity=".7"/><circle cx="22" cy="50" r="4" fill="#ff5d5d"/><circle cx="52" cy="38" r="4" fill="#ff5d5d"/><circle cx="58" cy="58" r="4" fill="#ff5d5d"/>`),
  pine:S(70,120,`<rect x="30" y="94" width="10" height="26" rx="3" fill="#7e5530"/><path d="M35 40 L66 98 H4 Z" fill="#2f7a44"/><path d="M35 20 L59 70 H11 Z" fill="#3a8c50"/><path d="M35 2 L52 42 H18 Z" fill="#4aa462"/>`),
  snowpine:S(70,120,`<rect x="30" y="94" width="10" height="26" rx="3" fill="#7e5530"/><path d="M35 40 L66 98 H4 Z" fill="#4d8f86"/><path d="M35 20 L59 70 H11 Z" fill="#5da59b"/><path d="M35 2 L52 42 H18 Z" fill="#f7fcff"/><path d="M16 60 L11 70 H59 L54 60 Q46 68 38 61 Q26 69 16 60 Z M12 84 L4 98 H66 L58 84 Q48 94 38 86 Q24 95 12 84 Z" fill="#f7fcff"/>`),
  palm:S(110,130,`<path d="M52 130 Q46 82 60 44 L68 46 Q58 86 64 130 Z" fill="#b98350"/><path d="M50 108 h13 M49 92 h12 M51 76 h12 M55 61 h11" stroke="#96653a" stroke-width="2.4"/><g fill="#3fa75a"><path d="M64 44 Q38 20 6 40 Q36 36 64 44Z"/><path d="M64 44 Q92 18 108 46 Q86 36 64 44Z"/><path d="M64 44 Q60 8 28 6 Q52 20 64 44Z"/><path d="M64 44 Q76 8 102 12 Q78 22 64 44Z"/><path d="M64 44 Q36 46 24 74 Q44 54 64 44Z"/><path d="M64 44 Q92 50 96 78 Q82 56 64 44Z"/></g><circle cx="58" cy="50" r="6" fill="#8a5a30"/><circle cx="70" cy="51" r="6" fill="#7a4d27"/>`),
  bush:S(100,50,`<circle cx="24" cy="34" r="20" fill="#58ab4c"/><circle cx="76" cy="34" r="20" fill="#4c9c43"/><circle cx="50" cy="26" r="25" fill="#69bd5b"/><rect x="6" y="36" width="88" height="14" rx="7" fill="#4c9c43"/><circle cx="38" cy="20" r="4" fill="#ffd1e0"/><circle cx="62" cy="28" r="4" fill="#ffd1e0"/><circle cx="24" cy="34" r="4" fill="#ffd1e0"/>`),
  flower:S(40,60,`<path d="M20 60 V28" stroke="#3f8f3a" stroke-width="4"/><path d="M20 48 Q6 46 6 36 Q18 36 20 48Z" fill="#58ab4c"/><g fill="#ff7fa8"><circle cx="20" cy="9" r="8"/><circle cx="31" cy="17" r="8"/><circle cx="27" cy="29" r="8"/><circle cx="13" cy="29" r="8"/><circle cx="9" cy="17" r="8"/></g><circle cx="20" cy="20" r="6.5" fill="#ffd34d"/>`),
  tulip:S(30,60,`<path d="M15 60 V26" stroke="#3f8f3a" stroke-width="4"/><path d="M15 52 Q28 48 27 34 Q16 38 15 52Z" fill="#58ab4c"/><path d="M3 6 L9 13 L15 3 L21 13 L27 6 V20 Q27 30 15 30 Q3 30 3 20Z" fill="#ffb02e"/>`),
  mushroom:S(60,60,`<path d="M21 30 H39 L42 58 Q30 62 18 58Z" fill="#fff1d8"/><path d="M2 34 Q4 4 30 4 Q56 4 58 34 Q30 42 2 34Z" fill="#e8483f"/><circle cx="18" cy="20" r="5.5" fill="#fff"/><circle cx="38" cy="14" r="4.5" fill="#fff"/><circle cx="46" cy="27" r="4" fill="#fff"/>`),
  cactus:S(70,100,`<rect x="26" y="8" width="18" height="92" rx="9" fill="#4d9e58"/><path d="M26 62 H14 Q8 62 8 54 V40" stroke="#4d9e58" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M44 50 H56 Q62 50 62 42 V30" stroke="#4d9e58" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M31 18 V92 M39 18 V92" stroke="#3b8346" stroke-width="2"/><circle cx="35" cy="8" r="6" fill="#ff7fa8"/>`),
  rock:S(90,50,`<path d="M4 50 Q4 22 28 18 Q42 2 62 14 Q86 20 86 50Z" fill="#9a93a6"/><path d="M28 18 Q42 2 62 14 Q50 22 28 18Z" fill="#b9b3c4"/>`),
  crystal:S(70,90,`<path d="M35 2 L52 28 L46 88 H24 L18 28Z" fill="#a98bff"/><path d="M35 2 L35 88 H24 L18 28Z" fill="#cbb8ff"/><path d="M10 44 L20 56 L20 88 H6 L2 58Z" fill="#7fd6ff"/><path d="M58 40 L68 54 L64 88 H50 L50 54Z" fill="#7fd6ff"/>`),
  volcano:S(160,110,`<path d="M2 110 L58 22 H102 L158 110Z" fill="#7b3a33"/><path d="M58 22 L102 22 L94 40 L104 66 L88 54 L80 78 L70 50 L60 60 Z" fill="#ff8a2b"/><path d="M62 22 H98 L88 34 H72Z" fill="#ffd34d"/><circle cx="70" cy="10" r="8" fill="#e9b7a4" opacity=".7"/><circle cx="88" cy="4" r="11" fill="#e9b7a4" opacity=".55"/>`),
  house:S(100,90,`<rect x="14" y="40" width="72" height="50" fill="#fff3da"/><path d="M4 44 L50 6 L96 44Z" fill="#ee6f5c"/><rect x="42" y="58" width="18" height="32" rx="3" fill="#a8693c"/><rect x="21" y="52" width="14" height="14" rx="2" fill="#9bd8f5" stroke="#c79a64" stroke-width="2"/><rect x="67" y="52" width="14" height="14" rx="2" fill="#9bd8f5" stroke="#c79a64" stroke-width="2"/>`),
  umbrella:S(90,90,`<path d="M45 30 L50 90" stroke="#b98350" stroke-width="4"/><path d="M3 40 Q12 4 45 4 Q78 4 87 40 Q45 28 3 40Z" fill="#ff6f6f"/><path d="M26 33 Q30 8 45 4 Q60 8 64 33 Q45 29 26 33Z" fill="#fff"/>`),
  snowman:S(70,90,`<circle cx="35" cy="64" r="25" fill="#fff"/><circle cx="35" cy="28" r="18" fill="#fff"/><circle cx="29" cy="25" r="2.4" fill="#333"/><circle cx="41" cy="25" r="2.4" fill="#333"/><path d="M35 29 L48 32 L35 34Z" fill="#ff8a2b"/><path d="M18 42 Q35 52 52 42 L52 48 Q35 58 18 48Z" fill="#e8483f"/><circle cx="35" cy="62" r="2.6" fill="#333"/><circle cx="35" cy="73" r="2.6" fill="#333"/>`),
  lamp:S(40,120,`<rect x="17" y="30" width="6" height="90" fill="#4a4668"/><circle cx="20" cy="22" r="19" fill="#ffe9a0" opacity=".35"/><circle cx="20" cy="22" r="11" fill="#ffe08a"/><rect x="10" y="114" width="20" height="6" rx="2" fill="#4a4668"/>`),
  balloon:S(70,100,`<path d="M35 2 Q66 4 64 36 Q60 58 42 70 H28 Q10 58 6 36 Q4 4 35 2Z" fill="#ff7b7b"/><path d="M35 2 Q50 14 48 40 Q46 58 40 70 H30 Q24 58 22 40 Q20 14 35 2Z" fill="#ffd34d"/><path d="M29 70 L31 84 M41 70 L39 84" stroke="#8a5a30" stroke-width="2"/><rect x="27" y="84" width="16" height="13" rx="3" fill="#b0733f"/>`),
};
/* items: [名, x%, bottom%, 高vmin, 動作?]；名唔喺 PROP 就當 emoji */
function scene(box, before, items, o){
  box.querySelectorAll(":scope > .kfScene").forEach(e=>e.remove());
  const el=mk("kfScene"+(o&&o.roll?" roll":"")); const half=o&&o.roll;
  mk("kfLight","",el);
  (half?[0,1]:[0]).forEach(k=>items.forEach(([n,x,b,h,mv],i)=>{
    const p=document.createElement("i"); if(PROP[n]) p.innerHTML=PROP[n]; else { p.textContent=n; p.style.fontSize=h*.86+"vmin"; p.style.lineHeight=h+"vmin"; p.style.fontStyle="normal"; }
    p.className = mv || (/tree|pine|palm|flower|tulip|bush/.test(n)?"sway":""); p.style.transform="translateX(-50%)";
    p.style.left=(half?(x+100*k)/2:x)+"%"; p.style.bottom=b+"%"; p.style.height=h+"vmin"; p.style.animationDelay=(-(i*.73)%4)+"s"; el.appendChild(p); }));
  box.insertBefore(el,before||null); return el;
}

/* ================= 貼紙簿 ================= */
const PAGES = [
  { id:"literacy", zh:"識字小戰士", items:[["🦊","狐狸","fox"],["🐼","熊貓","panda"],["🐨","樹熊","koala"],["🦁","獅子","lion"],["🦒","長頸鹿","giraffe"],["🦓","斑馬","zebra"],["🐘","大笨象","elephant"],["🦄","獨角獸","unicorn"]] },
  { id:"math", zh:"加減大冒險", items:[["👑","皇冠","crown"],["💎","鑽石","diamond"],["🏅","獎牌","medal"],["🔮","水晶球","crystal ball"],["🎈","氣球","balloon"],["🌟","星星","star"],["🏰","城堡","castle"],["🐲","小龍","dragon"]] },
  { id:"english", zh:"英文大擂台", items:[["🥊","拳套","boxing glove"],["⚽","足球","football"],["🏀","籃球","basketball"],["🎸","結他","guitar"],["🥁","鼓","drum"],["🎺","喇叭","trumpet"],["🎨","顏料","paint"],["🏆","獎盃","trophy"]] },
  { id:"castle", zh:"守城小英雄", items:[["🐙","八爪魚","octopus"],["🐳","鯨魚","whale"],["🐬","海豚","dolphin"],["🦀","螃蟹","crab"],["🐠","熱帶魚","fish"],["🐢","海龜","turtle"],["🦕","長頸龍","dinosaur"],["🦖","暴龍","T rex"]] },
  { id:"train", zh:"小火車排排坐", items:[["🚀","火箭","rocket"],["🚁","直升機","helicopter"],["🚒","消防車","fire engine"],["🚓","警車","police car"],["🚜","拖拉機","tractor"],["⛵","帆船","sailing boat"],["🎡","摩天輪","ferris wheel"],["🛸","飛碟","flying saucer"]] },
];
const TOTAL = PAGES.reduce((s,p)=>s+p.items.length,0);
function owned(){ try{ const a=JSON.parse(store.get("wg_stickers")||"[]"); return Array.isArray(a)?a:[]; }catch(e){ return []; } }
function pageCount(id){ const s=new Set(owned()), p=PAGES.find(p=>p.id===id); return p?p.items.filter(([e])=>s.has(e)).length:0; }
const books=[]; const paintBooks=()=>books.forEach(f=>f());

/* 開禮物攞貼紙。先攞呢隻遊戲嗰頁，齊咗先攞其他頁 */
function award(id, o){
  const en=o&&o.lang==="en", have=owned(), set=new Set(have);
  const left=p=>p.items.filter(([e])=>!set.has(e));
  const mine=left(PAGES.find(p=>p.id===id)||PAGES[0]), rest=PAGES.flatMap(left);
  const got = mine.length ? mine[0] : rest.length ? pick(rest) : null;
  if(got){ have.push(got[0]); store.set("wg_stickers",JSON.stringify(have)); paintBooks(); }
  return new Promise(res=>{
    const el=mk("kfOver",`<div class="rays"></div>`,document.body);
    const h=mk("kfTitle","",el); h.textContent = en?"Tap the present!":"撳開份禮物！";
    const g=document.createElement("button"); g.className="kfGift"; g.textContent="🎁"; g.setAttribute("aria-label",h.textContent); el.appendChild(g);
    jingle([659,784,988],.1); say(h.textContent,en?"en":"zh");
    let opened=false, done=false;
    function close(){ if(done) return; done=true; el.remove(); res(got); }
    function open(){ if(opened) return; opened=true;
      const stk=mk("kfStk big","",null); stk.textContent=got?got[0]:"💖"; g.replaceWith(stk);
      const name = got ? (en?got[2]:got[1]) : (en?"You have every sticker!":"貼紙全部齊晒！");
      h.textContent = name; jingle([523,659,784,1047,1319],.08); confetti(36);
      say(got ? (en?"You got a sticker! "+name:"攞到貼紙！"+name) : name, en?"en":"zh");
      setTimeout(()=>el.addEventListener("click",close),700); setTimeout(close,3600); }
    g.addEventListener("click",e=>{ e.stopPropagation(); open(); });
    setTimeout(open,6000);   // 冇撳都會自己開，唔會卡住
  });
}
function openBook(){
  const set=new Set(owned());
  const el=mk("kfSheet","",document.body); el.setAttribute("role","dialog"); el.setAttribute("aria-label","我的貼紙簿");
  el.innerHTML=`<header><h2>📒 我的貼紙簿 ${set.size}/${TOTAL}</h2><button class="kfX" aria-label="關閉">✕</button></header>`+
    PAGES.map(p=>`<section><h3><span>${p.zh}</span><span>${pageCount(p.id)}/${p.items.length}</span></h3><div class="kfGrid">`+
      p.items.map(([e,zh,en])=>`<button ${set.has(e)?`data-zh="${zh}" data-en="${en}" aria-label="${zh}"`:`disabled aria-label="未攞到"`}><span class="${set.has(e)?"kfStk":""}">${e}</span></button>`).join("")+`</div></section>`).join("");
  el.addEventListener("click",ev=>{
    if(ev.target.closest(".kfX")){ el.remove(); return; }
    const b=ev.target.closest("[data-zh]"); if(b){ const i=b._n=(b._n||0)+1; say(i%2?b.dataset.zh:b.dataset.en, i%2?"zh":"en"); }   // 撳一下中文，再撳英文
  });
  el.querySelector(".kfX").focus({preventScroll:true});
}
function bookButton(parent){
  const b=document.createElement("button"); b.className="kfBtn kfBook"; b.setAttribute("aria-label","打開貼紙簿"); parent.appendChild(b);
  const paint=()=>{ b.textContent="📒 "+owned().length+"/"+TOTAL; }; books.push(paint); paint(); b.addEventListener("click",openBook); return b;
}

window.KidFun={ music, jingle, banner, flash, shake, confetti, tickle, streak, reach, reached, levelMap, cover, scene, award, openBook, bookButton, owned, pageCount, PAGES, TOTAL, say };
})();
