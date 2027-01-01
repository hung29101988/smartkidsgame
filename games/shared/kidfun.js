/* KidFun — 全站遊戲共用嘅「好玩」零件（冇 build step，直接 <script src>）
   貼紙簿 / 背景音樂 / 三連擊 / 關卡地圖 / 場景佈置 / 紙碎同大字
   資料只存喺瀏覽器 localStorage：wg_stickers、wg_music、wg_lv_<game>、wg_day、wg_gifts */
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

.kfDay{ position:fixed; z-index:160; left:50%; top:max(1.4vmin,env(safe-area-inset-top)); transform:translateX(-50%); display:flex; align-items:center; gap:1vmin; padding:1vmin 2.6vmin; border-radius:50vmax; background:#fff; box-shadow:0 .8vmin 0 #f59a12,0 1.6vmin 3vmin rgba(40,30,80,.35); color:#8a3d00; font:900 max(16px,4.4vmin)/1 'Chiron GoRound TC',"PingFang HK",sans-serif; white-space:nowrap; pointer-events:none; animation:kfDay .5s cubic-bezier(.34,1.56,.64,1); }
.kfDay img{ display:block; width:max(26px,7vmin); height:max(26px,7vmin); object-fit:contain; } .kfDay i:not(.on) img{ filter:grayscale(1); opacity:.3; } .kfDay b{ margin-left:.8vmin; } @keyframes kfDay{ from{ transform:translate(-50%,-160%); } }
.kfGo{ display:flex; align-items:center; gap:3vmin; } .kfGo a,.kfGo button{ height:max(56px,13vmin); border:.8vmin solid #fff; border-radius:50vmax; color:#fff; font:900 max(20px,5.4vmin)/1 'Chiron GoRound TC',"PingFang HK",sans-serif; cursor:pointer; } .kfGo a{ display:flex; align-items:center; gap:1.4vmin; padding:0 4vmin; text-decoration:none; background:#e0487f; box-shadow:0 1vmin 0 #9c2453; } .kfGo a img{ height:9vmin; width:auto; } .kfGo button{ width:max(56px,13vmin); padding:0; background:#8b7fb0; box-shadow:0 1vmin 0 #5b5080; }
@media (prefers-reduced-motion: reduce){ .kfDay{ animation:none; } }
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

/* 衣櫃 */
.kfFit{ position:fixed; inset:0; z-index:150; display:flex; align-items:stretch; overflow:hidden; background:radial-gradient(circle at 28% 52%,#fff7d6 0,#ffd3ea 34%,#b79bff 100%); touch-action:manipulation; -webkit-user-select:none; user-select:none; animation:kfFade .2s; }
@keyframes kfFade{ from{ opacity:0; } }
.kfFit *{ box-sizing:border-box; }
.kfFit .stage{ position:relative; flex:0 0 42%; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; padding:0 0 5vmin; }
.kfFit .stage::after{ content:""; position:absolute; bottom:6vmin; width:46vmin; height:11vmin; border-radius:50%; background:linear-gradient(#fff,#ffd98a); box-shadow:0 2vmin 0 #e8a93c,0 3.4vmin 3vmin rgba(60,20,90,.35); }
.kfFit .stage img{ position:relative; z-index:1; width:50vmin; height:auto; margin-bottom:5vmin; cursor:pointer; filter:drop-shadow(0 1vmin 1vmin rgba(60,20,90,.25)); transform-origin:50% 100%; }
.kfFit .stage img.pop{ animation:kfWear .6s cubic-bezier(.34,1.56,.64,1); }
@keyframes kfWear{ 0%{ transform:scale(1.12,.78); } 45%{ transform:translateY(-6vmin) scale(.95,1.08); } 100%{ transform:none; } }
.kfFit .nm{ position:absolute; z-index:2; top:3vmin; left:3vmin; padding:1vmin 3.4vmin; border-radius:50vmax; background:#fff; color:#5a2ca0; font-weight:900; font-size:5vmin; box-shadow:0 .7vmin 0 #c9b2f5; }
.kfFit .side{ flex:1; min-width:0; display:flex; flex-direction:column; justify-content:center; padding:13vmin 3vmin 3vmin 0; gap:2vmin; }
.kfFit .grid{ display:grid; grid-template-columns:repeat(3,1fr); gap:2vmin; justify-content:center; }
.kfFit .grid button{ position:relative; height:22vmin; padding:0; border:.8vmin solid #fff; border-radius:4vmin; overflow:hidden; cursor:pointer; background:linear-gradient(#fff,#ffe9f5); box-shadow:0 .9vmin 0 #a487e0; }
.kfFit .grid button:active{ transform:translateY(.5vmin); box-shadow:0 .4vmin 0 #a487e0; }
.kfFit .grid img{ position:absolute; left:50%; top:4%; width:27vmin; max-width:none; margin-left:-13.5vmin; height:auto; pointer-events:none; }
.kfFit .grid .on{ border-color:#ffc02e; background:linear-gradient(#fffbe0,#ffe28a); } .kfFit .grid .on::after{ content:"✓"; position:absolute; right:1vmin; top:1vmin; width:6vmin; height:6vmin; border-radius:50%; background:#33b24a; color:#fff; font:900 4vmin/6vmin sans-serif; }
.kfFit .grid .lock{ background:linear-gradient(#d9cdf5,#bba8e8); } .kfFit .grid .lock img{ filter:brightness(0); opacity:.32; }
.kfFit .grid b{ position:absolute; left:50%; bottom:1vmin; transform:translateX(-50%); padding:.4vmin 2vmin; border-radius:50vmax; background:#fff; color:#5a2ca0; font-size:3.6vmin; font-weight:900; white-space:nowrap; }
.kfFit .grid .no{ animation:kfNo .35s; } @keyframes kfNo{ 25%{ transform:translateX(-1.2vmin); } 75%{ transform:translateX(1.2vmin); } }
.kfFit .kfX{ position:absolute; z-index:3; right:2.5vmin; top:2.5vmin; width:10vmin; height:10vmin; min-width:44px; min-height:44px; border-radius:50%; border:.7vmin solid #fff; background:#ff5f93; color:#fff; font-size:5vmin; line-height:1; font-weight:900; padding:0; cursor:pointer; box-shadow:0 .8vmin 0 #b52a5c; }
@media (max-aspect-ratio:1/1){ .kfFit{ flex-direction:column; background:radial-gradient(circle at 50% 26%,#fff7d6 0,#ffd3ea 34%,#b79bff 100%); } .kfFit .stage{ flex:0 1 46%; } .kfFit .side{ flex:1; justify-content:flex-start; padding:3vmin; } .kfFit .stage img{ width:58vmin; } .kfFit .grid button{ height:min(26vmin,15vh); } }
@media (min-aspect-ratio:16/9){ .kfFit .stage img{ width:56vmin; } }
.kfOver .kfNew{ width:62vmin; height:auto; animation:kfWear .7s cubic-bezier(.34,1.56,.64,1); }
.kfStage img[data-fit][src*="/of-"], .kfStage img[data-fit][src*="/n-cover-"]{ width:40vmin; max-width:40vmin !important; height:auto !important; } .kfHero img[src*="/of-"], .kfHero img[src*="/n-cover-"]{ height:30vmin; } #resultScreen .kfHero img[src*="/of-"], #resultScreen .kfHero img[src*="/n-cover-"]{ height:25vmin; }
@media (max-aspect-ratio:3/4){ .kfStage img[data-fit][src*="/of-"], .kfStage img[data-fit][src*="/n-cover-"]{ width:33vmin; max-width:33vmin !important; } }
@media (prefers-reduced-motion: reduce){ .kfFit *, .kfOver .kfNew{ animation:none !important; } }
.kfSheet{ position:fixed; inset:0; z-index:150; background:#fff3cf; overflow-y:auto; -webkit-overflow-scrolling:touch; touch-action:pan-y;
  font-family:'Baloo 2',"PingFang HK","PingFang TC",sans-serif; padding:16px 16px 40px; color:#5b4a32; }
.kfSheet .kfHead{ display:flex; align-items:center; justify-content:space-between; max-width:760px; margin:0 auto 12px; text-align:left; }
.kfSheet h2{ font-size:28px; font-weight:900; }
.kfSheet .kfX{ width:56px; height:56px; border-radius:50%; border:3px solid #5b4a32; background:#fff; font-size:26px; line-height:1; cursor:pointer; color:#5b4a32; padding:0; }
.kfSheet section{ max-width:760px; margin:0 auto 16px; background:#fff; border-radius:22px; padding:14px 16px; box-shadow:0 5px 0 rgba(0,0,0,.08); }
.kfSheet h3{ font-size:19px; font-weight:800; margin-bottom:8px; display:flex; justify-content:space-between; }
.kfGrid{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }
@media(min-width:620px){ .kfGrid{ grid-template-columns:repeat(8,1fr); } }
.kfGrid button{ aspect-ratio:1/1; border:none; border-radius:16px; background:#f4ecd6; font-size:clamp(34px,9vw,46px); line-height:1; padding:0; cursor:pointer; }
.kfGrid button:disabled{ cursor:default; } .kfGrid button:disabled span{ filter:brightness(0); opacity:.13; }
.kfGrid span{ display:block; width:100%; height:100%; padding:9%; box-sizing:border-box; } .kfGrid img{ display:block; width:100%; height:100%; object-fit:contain; pointer-events:none; }
.kfGrid .kfStk{ filter:drop-shadow(1.3px 0 .4px #fff) drop-shadow(-1.3px 0 .4px #fff) drop-shadow(0 1.3px .4px #fff) drop-shadow(0 -1.3px .4px #fff) drop-shadow(0 2px 2px rgba(0,0,0,.28)); }
.kfGift img,.kfStk.big img{ display:block; width:40vmin; height:40vmin; object-fit:contain; pointer-events:none; }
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

/* ================= 遊戲中嘅商業級外觀 ================= */
body{ --ink:#2b2f6b; --tray1:#4f8cf0; --tray2:#2a55c4; }
body[data-kf=math]{ --tray1:#ff9a4a; --tray2:#e2591f; } body[data-kf=english]{ --tray1:#f0587a; --tray2:#a81f5c; }
body[data-kf=castle]{ --tray1:#9a78f0; --tray2:#5a3cc0; } body[data-kf=train]{ --tray1:#3cc8b8; --tray2:#148a94; }
.kfBack,.kfFloor{ position:absolute; left:0; right:0; pointer-events:none; z-index:0; background-repeat:no-repeat; background-size:cover; }
.kfBack{ top:0; background-position:50% 100%; } .kfFloor{ bottom:0; background-position:50% 0; }
.kfScene i img{ height:100%; width:auto; max-width:none; display:block; } .kfLight{ background:linear-gradient(rgba(20,20,80,0) 60%,rgba(20,20,80,.2)); }
#arena .cloud,#arena .deco-trees,#stageDeco,#arena .floor,#world .cloud,#arena #ground{ display:none !important; } #arena #deco{ background:none !important; }

/* 掣 */
.kfBtn,#homeBtn{ border:.7vmin solid #fff !important; background:linear-gradient(#fff,#dcebff) !important; box-shadow:0 .8vmin 0 #8aa6dc,0 1.4vmin 2vmin rgba(20,20,70,.35) !important; }
.kfBook{ background:linear-gradient(#fff6c8,#ffd65c) !important; box-shadow:0 .8vmin 0 #d6952a,0 1.4vmin 2vmin rgba(20,20,70,.3) !important; }
.kfBtn:active,#homeBtn:active{ transform:translateY(.5vmin); }

/* 答案托盤 */
#choices{ position:relative; z-index:6; background:radial-gradient(rgba(255,255,255,.13) 0 1.1vmin,transparent 1.2vmin) 0 0/6vmin 6vmin,linear-gradient(var(--tray1),var(--tray2)) !important; border-top:.9vmin solid #fff; box-shadow:0 -.8vmin 2.4vmin rgba(20,20,70,.3); }
#choices .choice{ color:var(--ink); border-radius:5vmin; box-shadow:0 1.3vmin 0 var(--e,rgba(0,0,0,.2)),0 2.2vmin 2.4vmin rgba(20,15,70,.35); }
#choices .choice:nth-child(1){ background:linear-gradient(#fff 0,#ffe3e8 46%,#ffc4cf 100%); --e:#d9607a; } #choices .choice:nth-child(2){ background:linear-gradient(#fff 0,#e0f0ff 46%,#b4dafe 100%); --e:#4f8fd6; }
#choices .choice:nth-child(3){ background:linear-gradient(#fff 0,#e6fadf 46%,#bcebaa 100%); --e:#5fae4c; } #choices .choice:nth-child(4){ background:linear-gradient(#fff 0,#fff3cf 46%,#ffdc85 100%); --e:#d69a2a; }
#choices .choice.right{ --e:#13803a; background:linear-gradient(#9df5a8,#35cc62 50%,#22ad4e) !important; } #choices .choice.wrong{ --e:#5c6270; }

/* 血條、分數牌 */
#battleScreen .hpPanel{ background:linear-gradient(#4a5ad0,#2c3694); border:.7vmin solid #fff; box-shadow:0 .9vmin 0 #1c2468,0 1.8vmin 2.4vmin rgba(20,20,70,.35); }
#battleScreen .lvBadge{ background:linear-gradient(#ffe27a,#ff9d1f); color:#6b2c00; border:.5vmin solid #fff; border-radius:50%; min-width:6.4vmin; height:6.4vmin; line-height:5.4vmin; padding:0; text-align:center; margin:-1.4vmin 0 -1.4vmin -.4vmin; box-shadow:0 .5vmin 0 rgba(0,0,0,.25); }
.hpBarOuter,#hud .hpbar,#hud .wb{ background:#171b4a !important; border:.5vmin solid rgba(255,255,255,.9) !important; border-radius:50vmax !important; box-shadow:inset 0 .5vmin .5vmin rgba(0,0,0,.4); }
.hpBarInner,.hpfill,.wb i{ border-radius:50vmax !important; box-shadow:inset 0 .9vmin 0 rgba(255,255,255,.45),inset 0 -.6vmin 0 rgba(0,0,0,.14); }
.hpBarOuter{ height:4vmin !important; }
.kfStreak{ background:rgba(20,20,80,.6); border:.4vmin solid rgba(255,255,255,.75); }
#hearts,#plyHearts{ filter:drop-shadow(0 .4vmin 0 rgba(60,0,30,.35)); }
#gameScreen #progress,#gameScreen #coins,#gameScreen #lvBadge,#gameScreen #monLeft{ border:.5vmin solid #fff; border-radius:50vmax; }
#gameScreen #progress{ background:linear-gradient(#7ddc5a,#3a9a3a); box-shadow:0 .7vmin 0 #246b28; } #gameScreen #coins{ background:linear-gradient(#fff3b0,#ffcf4a); box-shadow:0 .7vmin 0 #c98a1c; }
#gameScreen #lvBadge{ background:linear-gradient(#ffe27a,#ff9d1f); color:#6b2c00; box-shadow:0 .6vmin 0 #b8640a; } #gameScreen #monLeft{ background:linear-gradient(#4a5ad0,#2c3694); color:#fff; box-shadow:0 .6vmin 0 #1c2468; }
body[data-kf=castle] #hud{ background:linear-gradient(#8a68e8,#5a3cc0); border-bottom:.8vmin solid #fff; box-shadow:0 .8vmin 2vmin rgba(20,20,70,.35); }
#hud .portrait{ border:.8vmin solid #fff; border-radius:3vmin; background:linear-gradient(#ffe9a8,#ff9d4a) !important; box-shadow:0 .8vmin 0 rgba(20,10,60,.55); } #hud #oppPortrait{ background:linear-gradient(#7a6af0,#33208a) !important; }
#hud .hpname{ font-family:'Baloo 2',sans-serif; font-size:3.8vmin; -webkit-text-stroke:.9vmin #2a1c5c; paint-order:stroke fill; } #hud .hpbar{ height:4.6vmin; }
#hud #vs{ font-family:'Baloo 2',sans-serif; font-size:8.6vmin; line-height:1; padding-top:1vmin; color:#ffe14d; -webkit-text-stroke:1.4vmin #b3182f; paint-order:stroke fill; text-shadow:0 1vmin 0 #5c0b2c; transform:rotate(-8deg); }

/* 對話框 */
#bubble,#qBubble{ background:linear-gradient(#fff 55%,#e4f0ff) !important; border-color:var(--ink) !important; box-shadow:0 1.1vmin 0 var(--ink),0 2.4vmin 3.4vmin rgba(20,20,70,.35) !important; }
#bubbleTail path[stroke]{ stroke:var(--ink); } #qBubble::after,#bubble::after{ border-top-color:var(--ink) !important; } #qText,#bubbleWord{ color:var(--ink) !important; }
#speakBtn{ background:linear-gradient(#ffe88a,#ffb52e) !important; box-shadow:0 .6vmin 0 #c87a12 !important; }
#arena .platform{ background:radial-gradient(closest-side,rgba(20,15,60,.42),rgba(20,15,60,.16) 72%,rgba(20,15,60,0)) !important; }
#plySprite svg,#oppSprite svg{ filter:drop-shadow(.35vmin 0 0 #fff) drop-shadow(-.35vmin 0 0 #fff) drop-shadow(0 -.35vmin 0 #fff) drop-shadow(0 1vmin 1vmin rgba(20,15,60,.35)); }

/* 橫向闖關 */
#world #bgFar{ width:100%; height:80%; bottom:20%; opacity:1; background-repeat:repeat-x; background-size:124vh 100%; background-position:0 100%; animation:kfFar 26s linear infinite paused; } #world #bgFar.scroll{ animation-play-state:running; }
@keyframes kfFar{ to{ background-position:-124vh 100%; } }
#world #ground{ border-top:none; background-repeat:repeat-x; background-size:49.6vh 100%; background-position:0 0; animation:kfGnd 2.2s linear infinite paused; } #world #ground.scroll{ animation:kfGnd 2.2s linear infinite; }
@keyframes kfGnd{ to{ background-position:-49.6vh 0; } }

/* 火車：彩色車卡 */
body[data-kf=train] #topbar,body[data-kf=train] #yard{ position:relative; z-index:3; }
body[data-kf=train] #prompt{ background:linear-gradient(#fff,#e6f2ff); border:.6vmin solid #fff; color:var(--ink); box-shadow:0 .9vmin 0 #8aa6dc,0 1.6vmin 2vmin rgba(20,20,70,.25); }
body[data-kf=train] #station{ background:linear-gradient(#ffe27a,#ff9d1f); color:#6b2c00; border:.5vmin solid #fff; box-shadow:0 .7vmin 0 #b8640a; }
body[data-kf=train] #sayBtn{ border:.6vmin solid #fff; background:linear-gradient(#9df5a8,#22ad4e); box-shadow:0 .8vmin 0 #13803a; }
body[data-kf=train] #yard{ background:radial-gradient(rgba(255,255,255,.13) 0 1.1vmin,transparent 1.2vmin) 0 0/6vmin 6vmin,linear-gradient(var(--tray1),var(--tray2)); border-top:.9vmin solid #fff; box-shadow:0 -.8vmin 2.4vmin rgba(20,20,70,.3); }
body[data-kf=train] .card{ border-radius:3.4vmin; border:.8vmin solid #fff; box-shadow:0 0 0 .5vmin rgba(43,47,107,.25),0 1.5vmin 0 #0d6470,0 2.4vmin 2.6vmin rgba(10,30,60,.35); }

/* 結算畫面 */
.kfEnd{ background:radial-gradient(circle at 50% 38%,#fffbe0 0,#ffe07a 40%,#ff9d3c 100%) !important; gap:2vmin !important; overflow:hidden; }
.kfEnd.lose{ background:radial-gradient(circle at 50% 38%,#e6f6ff 0,#8cc8ff 42%,#3f6fdc 100%) !important; }
.kfEnd > *{ position:relative; z-index:1; } .kfEnd .kfRays{ position:absolute; z-index:0; left:50%; top:38%; width:200vmax; height:200vmax; margin:-100vmax 0 0 -100vmax; background:repeating-conic-gradient(rgba(255,255,255,.35) 0 10deg,transparent 10deg 20deg); animation:kfSpin 40s linear infinite; }
.kfRibbon{ font-family:'Baloo 2','Chiron GoRound TC',"PingFang HK",sans-serif; font-weight:900; font-size:9vmin; line-height:1.25; color:#fff; padding:.8vmin 9vmin 1vmin; white-space:nowrap; text-shadow:0 .6vmin 0 rgba(90,0,40,.45);
  background:linear-gradient(#ff6f94,#e0265e); border:.8vmin solid #fff; border-radius:3vmin; box-shadow:0 1.1vmin 0 #9c1240,0 2.4vmin 3vmin rgba(90,20,40,.35); }
.kfEnd.lose .kfRibbon{ background:linear-gradient(#8a7af5,#5238c8); box-shadow:0 1.1vmin 0 #33208a,0 2.4vmin 3vmin rgba(30,20,90,.35); }
@media (max-aspect-ratio:3/4){ .kfStage img[src*="/3d/"]{ max-width:29vmin; height:auto !important; object-fit:contain; } }
.kfHero{ display:flex; align-items:flex-end; justify-content:center; font-size:15vmin; line-height:1; animation:kfBob 1.6s ease-in-out infinite; } .kfHero img{ height:25vmin; width:auto; } .kfHero span{ margin-left:-3vmin; filter:drop-shadow(0 .8vmin .6vmin rgba(60,30,0,.3)); }
.kfEnd .endScore,.kfEnd #resultScore,.kfEnd .sub{ font-size:5.4vmin !important; color:var(--ink) !important; background:linear-gradient(#fff,#eef5ff) !important; border:.6vmin solid #fff; border-radius:50vmax !important; padding:.5vmin 5vmin !important; box-shadow:0 .9vmin 0 rgba(120,50,0,.28) !important; }
.kfEnd #resultStars,.kfEnd .endStars{ font-size:7.4vmin; line-height:1; min-height:0; letter-spacing:.6vmin; filter:drop-shadow(0 .7vmin 0 rgba(160,70,0,.35)); }
.kfEnd #learnedWords{ max-height:17vmin; padding:.6vmin 1vmin 1.2vmin; flex:0 1 auto; } .kfEnd .learnedChip{ font-size:3.8vmin; color:var(--ink); }
.kfEnd .endBtn,.kfEnd #againBtn,#nextBtn,.kfEnd .replay{ border:1vmin solid #fff; color:#7a3b00; background:linear-gradient(#ffee95 0,#ffd23f 48%,#ffb81f 52%,#ff9d0a 100%) !important; box-shadow:0 1.2vmin 0 #c26a00,0 2.4vmin 3vmin rgba(20,20,70,.35) !important; }
.kfEnd .endBtn,.kfEnd #againBtn{ flex:none; width:16vmin; height:16vmin; font-size:8vmin; font-weight:900; }
#victoryBadge{ background:linear-gradient(#ff6f94,#e0265e) !important; box-shadow:0 1.1vmin 0 #9c1240,0 2.4vmin 3vmin rgba(90,20,40,.35) !important; font-family:'Baloo 2','Chiron GoRound TC',"PingFang HK",sans-serif; }
.explainInner{ border:1vmin solid #fff !important; background:linear-gradient(#fff,#eaf3ff) !important; box-shadow:0 1.6vmin 0 #8aa6dc,0 4vmin 6vmin rgba(20,20,70,.4) !important; } #explainWord,#explainDesc{ color:var(--ink) !important; }
@media (prefers-reduced-motion: reduce){ .kfEnd .kfRays,.kfHero{ animation:none; } }
#plySprite svg ellipse[fill^="rgba(0,0,0"],#oppSprite svg ellipse[fill^="rgba(0,0,0"]{ display:none; }
body[data-kf=english] #plySprite{ width:28vmin; height:31.5vmin; }
body[data-kf=castle] #bubble::after{ bottom:-4.6vmin; } #qBubble::after{ bottom:-4.4vmin !important; }
body[data-kf=train] #train{ gap:1.8vmin; }
.kfEnd > .fwd{ position:absolute; } .kfEnd > *{ flex:none; } .kfEnd #learnedWords{ max-height:18.6vmin; }
#resultScreen .kfHero img{ height:18vmin; } #resultScreen .kfHero{ font-size:12vmin; }
.kfEnd .endSub{ color:#fff !important; font-size:4.8vmin !important; text-shadow:0 .4vmin 0 #2a48a8; }
.kfEnd .partyRow{ max-width:min(94vw,130vmin); gap:.6vmin 1vmin; } .kfEnd .partyGuy{ height:8vmin; } #winScreen.kfEnd .partyRow + .endScore{ margin-top:-.6vmin; }
body[data-kf=castle] .kfHero img{ height:20vmin; }
#clearTitle{ font-family:'Baloo 2',sans-serif; color:#ffe14d; -webkit-text-stroke:1.2vmin #b3182f; paint-order:stroke fill; text-shadow:0 1vmin 0 #5c0b2c; }
#clearScreen{ background:url(/assets/art/back-night.webp?v=20261227b) center/cover !important; } #clearSub{ text-shadow:0 .4vmin 0 #101a4a; opacity:1; }
#nextBtn{ font-size:0; position:relative; } #nextBtn::before{ content:""; position:absolute; left:54%; top:50%; transform:translate(-50%,-50%); border-left:5.6vmin solid #7a3b00; border-top:3.6vmin solid transparent; border-bottom:3.6vmin solid transparent; }
@media (prefers-reduced-motion: reduce){ .kfLogo, .kfStage img{ animation:none !important; } .kfScene i, .kfOver .rays, .kfGift, .kfMap button{ animation:none !important; } .kfScene i{ transform:translateX(-50%); } }
/* ================= UI v2：六隻遊戲同一套掣同頂欄 =================
   --kb 圓掣大細（手機最少 44px，細路先撳得中）；--kx = 左上角兩粒掣之後嘅起點 */
:root{ --kb:max(44px,8.5vmin); --kx:calc(var(--kb)*2 + 7vmin);
  --i-note:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 17.5V6l10-2.2v11.4' fill='none' stroke='%235238c8' stroke-width='2.6' stroke-linejoin='round' stroke-linecap='round'/%3E%3Cellipse cx='6.4' cy='17.8' rx='3.5' ry='2.8' fill='%235238c8'/%3E%3Cellipse cx='16.4' cy='15.6' rx='3.5' ry='2.8' fill='%235238c8'/%3E%3C/svg%3E");
  --i-say:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3.5 9.3v5.4h3.6l5 4.2V5.1l-5 4.2z' fill='%236b2c00' stroke='%236b2c00' stroke-width='1.6' stroke-linejoin='round'/%3E%3Cpath d='M15.6 9a4.4 4.4 0 0 1 0 6M18.4 6.2a8.3 8.3 0 0 1 0 11.6' fill='none' stroke='%236b2c00' stroke-width='2.3' stroke-linecap='round'/%3E%3C/svg%3E");
  --i-lock:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M7.5 11V8a4.5 4.5 0 0 1 9 0v3' fill='none' stroke='%237d8bb8' stroke-width='2.6'/%3E%3Crect x='4.6' y='10.4' width='14.8' height='10.4' rx='3' fill='%237d8bb8'/%3E%3Ccircle cx='12' cy='15.4' r='1.8' fill='%23fff'/%3E%3C/svg%3E");
  --i-redo:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M18.6 14.5A7 7 0 1 1 17 7.2' fill='none' stroke='%237a3b00' stroke-width='3.4' stroke-linecap='round'/%3E%3Cpath d='M19.8 3.2v6.6h-6.6z' fill='%237a3b00' stroke='%237a3b00' stroke-width='1.4' stroke-linejoin='round'/%3E%3C/svg%3E"); }
.kfPic{ display:inline-block; width:1em; height:1em; object-fit:contain; vertical-align:-.14em; pointer-events:none; }
.kfPic.no{ filter:brightness(0); opacity:.28; }
#homeBtn,#kfMusic{ position:fixed !important; z-index:120; top:1.8vmin !important; width:var(--kb) !important; height:var(--kb) !important; max-width:none !important; max-height:none !important; font-size:0 !important; padding:0; }
#homeBtn{ left:1.8vmin !important; } #kfMusic{ left:calc(var(--kb) + 3.4vmin) !important; }
#homeBtn::before,#kfMusic::before,#speakBtn::before,#sayBtn::before,#fcSay::before{ content:""; width:66%; height:66%; background:center/contain no-repeat; pointer-events:none; }
#homeBtn::before{ background-image:url(/assets/art/3d/prop-house.webp?v=1); width:74%; height:74%; } #kfMusic::before{ background-image:var(--i-note); }
#speakBtn,#sayBtn,#fcSay{ display:flex !important; align-items:center; justify-content:center; font-size:0 !important; padding:0; border:.6vmin solid #fff !important; background:linear-gradient(#ffe88a,#ffb52e) !important; box-shadow:0 .7vmin 0 #c87a12 !important; }
#speakBtn::before,#sayBtn::before,#fcSay::before{ background-image:var(--i-say); }
#speakBtn{ width:9vmin !important; height:9vmin !important; min-width:36px; min-height:36px; } #sayBtn{ width:var(--kb) !important; height:var(--kb) !important; max-width:none !important; max-height:none !important; }
.kfBook,#roomBtn{ height:var(--kb) !important; } .kfBook .kfPic,#roomBtn .kfPic{ font-size:1.35em; }
.screen.kfCover > .kfBook{ top:1.8vmin; }

/* 三連擊、星星、心心 */
.kfStreak{ padding:.7vmin 1.4vmin; background:linear-gradient(#4a5ad0,#2c3694); border:.5vmin solid #fff; box-shadow:0 .6vmin 0 #1c2468; } .kfStreak b{ display:block; width:4vmin; height:4vmin; font-size:4vmin; filter:brightness(0) invert(1); opacity:.3; }
.kfStreak b .kfPic{ display:block; } .kfStreak b.on{ filter:none; opacity:1; }
#hearts{ font-size:5.6vmin !important; } #plyHearts{ font-size:5vmin !important; }
#hearts,#plyHearts{ display:inline-flex; align-items:center; gap:.5vmin; letter-spacing:0 !important; }

/* 關卡地圖：路軌 + 圓牌 */
.kfMap{ position:relative; gap:2vmin; padding:1.2vmin 2.4vmin 1.8vmin; border-radius:50vmax; background:rgba(255,255,255,.62); border:.6vmin solid #fff; box-shadow:0 .8vmin 0 rgba(20,20,70,.16); }
.kfMap::before{ content:""; position:absolute; left:8vmin; right:8vmin; top:50%; height:1.2vmin; margin-top:-.8vmin; border-radius:1vmin; background:repeating-linear-gradient(90deg,#fff 0 2vmin,rgba(120,135,190,.4) 2vmin 3.4vmin); }
.kfMap button{ width:max(44px,11vmin); height:max(44px,11vmin); flex:none; display:flex; align-items:center; justify-content:center; font-size:max(26px,7vmin); }
.kfMap button:disabled{ opacity:1; background:linear-gradient(#f3f6ff,#d5dcf2); border-color:#fff; box-shadow:0 .6vmin 0 rgba(60,75,140,.25); font-size:0; } .kfMap button:disabled::before{ content:""; width:52%; height:52%; background:var(--i-lock) center/contain no-repeat; }
.kfMap button.now{ border-color:#ff9d1f; } .kfMap button em{ background:#35b34e; border:.4vmin solid #fff; box-sizing:content-box; width:max(16px,4.4vmin); height:max(16px,4.4vmin); font-size:max(12px,3vmin); line-height:max(16px,4.4vmin); right:-1.2vmin; bottom:-1.2vmin; font-style:normal; }

/* 完成畫面 */
.kfEnd .endBtn,.kfEnd #againBtn{ width:18vmin; height:18vmin; } .kfEnd #againBtn,.kfEnd .endBtn{ font-size:0 !important; display:flex; align-items:center; justify-content:center; } .kfEnd #againBtn::before,.kfEnd .endBtn::before{ content:""; width:58%; height:58%; background:var(--i-redo) center/contain no-repeat; }
.kfEnd .replay .kfPic{ font-size:1.3em; } .kfHero span{ font-size:17vmin; margin-left:-4vmin; } .kfHero span .kfPic{ display:block; }

/* 各遊戲頂欄：由兩粒掣之後開始，唔再互相遮住 */
body[data-kf=literacy] #oppHpPanel{ left:var(--kx); top:1.8vmin; height:var(--kb); min-width:34vmin; padding:0 2vmin; } body[data-kf=literacy] #bubble{ top:46%; }
body[data-kf=english] #hud{ padding:1.8vmin var(--kx) 0; } body[data-kf=english] #hud .portrait{ width:12vmin; height:12vmin; }
body[data-kf=math] #hud{ padding:1.8vmin 2vmin 0 var(--kx); min-height:calc(var(--kb) + 1.8vmin); }
body[data-kf=math] #gearRow{ background:linear-gradient(#4a5ad0,#2c3694); border:.5vmin solid #fff; border-radius:50vmax; padding:.8vmin; box-shadow:0 .7vmin 0 #1c2468; top:1.8vmin; }
body[data-kf=math] #gearRow i:not(.got){ background:rgba(255,255,255,.16); border-color:rgba(255,255,255,.35); } body[data-kf=math] #gearRow i:not(.got) img{ filter:brightness(0) invert(1); opacity:.4; }
body[data-kf=literacy] #gearRow i:not(.got){ background:rgba(255,255,255,.14); } body[data-kf=literacy] #gearRow i:not(.got) img{ filter:brightness(0) invert(1); opacity:.4; }
body[data-kf=castle] #hud{ padding:1.8vmin 2vmin 1.8vmin var(--kx); min-height:calc(var(--kb) + 4.4vmin); } #wallBox .ic{ font-size:7vmin; } #wallBox .ic .kfPic{ transform:scale(1.45); }
body[data-kf=shop] #top{ height:auto; min-height:calc(var(--kb) + 4vmin); padding-left:var(--kx); } body[data-kf=shop] #top > .kfStreak{ align-self:flex-start; margin-top:calc((var(--kb) - 6.4vmin)/2); }
body[data-kf=shop] #trips{ height:var(--kb); background:linear-gradient(#4a5ad0,#2c3694); box-shadow:0 .7vmin 0 #1c2468; } body[data-kf=shop] #trips i:not(.on):not(.now){ filter:brightness(0) invert(1); opacity:.32; }
body[data-kf=train] #topbar{ padding:1.8vmin 1.8vmin 0 var(--kx); } body[data-kf=train] #prompt{ min-height:var(--kb); padding-top:0; padding-bottom:0; } body[data-kf=train] #station{ min-height:calc(var(--kb)*.72); display:flex; align-items:center; }
body[data-kf=train] #route i.here{ font-size:6vmin; } body[data-kf=train] #route i.gift{ font-size:4.4vmin; }
#fcTop{ height:auto !important; min-height:calc(var(--kb) + 3.6vmin); padding-left:var(--kx) !important; }

body[data-kf=train] #prompt{ font-size:clamp(18px,5vmin,40px); } body[data-kf=train] #station{ font-size:clamp(15px,4.4vmin,34px); }
@media (min-aspect-ratio:1/1){ body[data-kf=english] #arena > .kfStreak{ left:auto; right:1.8vmin; top:calc((var(--kb) - 3.4vmin)/2); transform:none; z-index:31; } .screen.kfCover{ padding-top:11vmin; padding-bottom:2vmin; gap:1.6vmin !important; } .kfCover .kfLogo{ width:min(80vmin,900px); } .screen.kfCover #playBtn{ margin-bottom:4vmin; } body[data-kf=math] #hud > .kfStreak{ position:absolute; left:var(--kx); top:calc(var(--kb) + 3vmin); } body[data-kf=math] #hud > #coins{ position:absolute; left:calc(var(--kx) + 19vmin); top:calc(var(--kb) + 3vmin); } }
@media (max-aspect-ratio:1/1){
  body[data-kf=english] #hud{ padding:calc(var(--kb) + 4vmin) 2vmin 0; } body[data-kf=english] #arena > .kfStreak{ top:calc(var(--kb) + 16vmin); }
  body[data-kf=math] #hud > .kfStreak{ position:absolute; right:2vmin; top:calc(var(--kb) + 4vmin); } body[data-kf=math] #gearRow{ left:2vmin; top:calc(var(--kb) + 4vmin); }
  body[data-kf=castle] #hud{ flex-wrap:wrap; row-gap:2.6vmin; padding-left:2vmin; } body[data-kf=castle] #lvBadge{ margin-left:calc(var(--kx) - 2vmin); min-height:calc(var(--kb)*.8); display:flex; align-items:center; margin-top:calc(var(--kb)*.1); }
  body[data-kf=castle] #monLeft{ order:1; margin-left:auto; } body[data-kf=castle] #lvBadge,body[data-kf=castle] #monLeft{ font-size:5vmin; } body[data-kf=castle] #wallBox{ order:2; flex:1 1 55%; } body[data-kf=castle] #hud > .kfStreak{ order:3; }
  body[data-kf=train] #topbar{ flex-wrap:wrap; row-gap:2.4vmin; } body[data-kf=train] #station{ margin-left:auto; } body[data-kf=train] #prompt{ order:3; flex:1 0 100%; margin-left:calc(1.8vmin - var(--kx)); font-size:clamp(18px,5.6vmin,34px); padding-top:1.4vmin; padding-bottom:1.4vmin; justify-content:center; }
  .kfStreak b{ width:5vmin; height:5vmin; font-size:5vmin; } #hearts{ font-size:6vmin !important; } #gameScreen #progress,#gameScreen #coins{ font-size:4.6vmin; }
  body[data-kf=shop] #top{ gap:1vmin; } body[data-kf=shop] #trips{ padding:0 1.6vmin; gap:.6vmin; }
  body[data-kf=literacy] #choices .choice,body[data-kf=math] #choices .choice{ font-size:min(24vmin,200px); }
  .kfMap{ gap:1.4vmin; padding-left:1.8vmin; padding-right:1.8vmin; } .kfMap button{ width:13.4vmin; height:13.4vmin; }
}
@media (max-aspect-ratio:1/1){ #fcTop{ flex-wrap:wrap; row-gap:1.6vmin; } #fcTitle{ order:3; flex:1 0 100%; margin-left:calc(1.8vmin - var(--kx)); text-align:center; font-size:7vmin !important; } #fcDots{ margin-left:0 !important; } #fcTop .kfBook{ margin-left:auto; } }
@media (min-aspect-ratio:1/1) and (max-height:480px){ .kfCover > .brandMini{ display:none; } .screen.kfCover{ padding-top:5vmin; } body[data-kf=shop] .screen.kfCover{ padding-top:7vmin; } #roomBtn{ left:var(--kx) !important; transform:none !important; } }
body[data-kf=shop] .kfEnd #againBtn::before{ width:0; height:0; margin-left:1.6vmin; background:none; border-left:7vmin solid #7a3b00; border-top:4.6vmin solid transparent; border-bottom:4.6vmin solid transparent; }
.kfEnd .replay{ font-size:5.4vmin !important; } #resultScreen.kfEnd #learnedWords{ max-width:min(94vw,130vmin) !important; width:auto; max-height:none; }
@media (min-aspect-ratio:1/1){ #resultScreen.kfEnd{ gap:1.5vmin !important; } #resultScreen.kfEnd #againBtn{ width:15vmin; height:15vmin; } }
#resultScreen.kfEnd .learnedChip{ font-size:3.6vmin; padding:.7vmin 1.7vmin; } #resultScreen.kfEnd #learnedWords{ gap:1.1vmin; }
@media (min-aspect-ratio:1/1){ #resultScreen.kfEnd{ padding:2vmin; } #resultScreen.kfEnd #resultStars{ font-size:6vmin; } #resultScreen.kfEnd .kfHero img{ height:17vmin; } #resultScreen.kfEnd .kfHero span{ font-size:14vmin; }
  body[data-kf=train] #prompt.long{ font-size:clamp(16px,4vmin,34px); white-space:nowrap; } body[data-kf=train] #prompt.long #route i:not(.here):not(.gift){ display:none; } body[data-kf=train] #prompt.long #route{ gap:.5vmin; } }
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
  shop:    { bpm:118, mel:[67,0,64,67,72,0,71,69,67,0,64,0,62,64,65,0, 69,0,65,69,74,0,72,71,72,0,67,0,72,0,0,0], bass:[48,48,45,43,41,50,43,48] },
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
  box.addEventListener("click",()=>{ const s=box.querySelector("svg,img.on"); if(!s||s._tk) return; s._tk=true;
    jingle([880,1175,988,1319],.06,"sine",.12);
    s.animate([{transform:"scale(1) rotate(0)"},{transform:"scale(1.12,.9) rotate(-7deg)"},{transform:"scale(.92,1.1) rotate(7deg)"},{transform:"scale(1.08,.94) rotate(-5deg)"},{transform:"scale(1) rotate(0)"}],{duration:520});
    setTimeout(()=>{ s._tk=false; },540); });
}

/* 3D 小圖（取代 emoji，唔同機款睇落都一樣）*/
const pic3=(n,c)=>`<img class="kfPic${c?" "+c:""}" src="/assets/art/3d/${n}.webp?v=2" alt="">`;
const svgPic=(body,c)=>`<svg class="kfPic${c?" "+c:""}" viewBox="0 0 24 24" aria-hidden="true">${body}</svg>`;
const HEART='<path d="M12 21C5 15.8 2.2 12.2 2.2 8.2 2.2 5 4.6 2.8 7.4 2.8c2 0 3.7 1 4.6 2.8.9-1.8 2.6-2.8 4.6-2.8 2.8 0 5.2 2.2 5.2 5.4 0 4-2.8 7.6-9.8 12.8z" ';
const hearts=(n,max)=>Array.from({length:max},(_,i)=>svgPic(HEART+(i<n?'fill="#ff3f5e" stroke="#fff" stroke-width="1.8"/><path d="M6 8.6c0-1.500.9-2.600 2.200-2.700" fill="none" stroke="#fff" stroke-width="1.900" stroke-linecap="round" opacity=".9"/>':'fill="rgba(20,20,70,.35)" stroke="#fff" stroke-width="1.8"/>'))).join("");
const flagPic=()=>svgPic('<path d="M5 2.500v19" stroke="#fff" stroke-width="2.800" stroke-linecap="round"/><path d="M6.200 3.400 20 7.800 6.200 13z" fill="#ff4b5c" stroke="#fff" stroke-width="1.400" stroke-linejoin="round"/>');
const stars=n=>pic3("star").repeat(n);
const LV_PIC={ "🌳":"prop-tree","🏖️":"prop-umbrella","🌲":"prop-pine","🌋":"prop-volcano","💎":"w-diamond","👑":"w-crown","🍎":"w-apple","🐶":"w-dog","🥕":"w-carrot","🍍":"w-pineapple","🐼":"w-panda","🐉":"w-dragon","🥛":"w-milk","🧦":"w-socks","🍰":"w-cake","🧸":"w-bear" };

/* ================= 三連擊計 ================= */
function streak(parent, before){
  const el=document.createElement("span"); el.className="kfStreak"; el.innerHTML=`<b>${pic3("w-lightning")}</b>`.repeat(3); parent.insertBefore(el,before||null);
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
      b.disabled=!open; b.innerHTML=open?`${LV_PIC[ic]?pic3(LV_PIC[ic]):ic}<em>${i+1}</em>`:""; b.setAttribute("aria-label",(o.label||"第")+(i+1)); if(i===max) b.className="now";
      b.addEventListener("click",()=>o.pick(i)); el.appendChild(b); });
  }
  draw(); return { draw, current:()=>Math.min(reached(o.id),o.icons.length-1) };
}

/* ================= 封面式開始畫面 =================
   screen 入面：標題圖 → 左角色 + 開始掣 + 右角色 → 關卡地圖 */
function cover(screen, o){
  const A="/assets/art/", q=".webp?v=20261227b";
  document.body.dataset.kf=o.id; screen.classList.add("kfCover"); screen.style.backgroundImage=`url(${A}bg-${o.id}${q})`;
  const t=screen.querySelector(".logo,.stitle"), name=t.textContent.trim();
  t.innerHTML=`<img class="kfLogo" src="${A}logo-${o.id}${q}" alt="${name}">`;
  const st=mk("kfStage"+(o.wide?" wide":"")), btn=document.getElementById("playBtn"), im=n=>{ const e=new Image(); e.src=A+(n.includes("/")?n:"spr-"+n)+q; e.alt=""; dress(e,n); return e; };
  t.insertAdjacentElement("afterend",st);
  if(o.wide){ st.append(im(o.wide),btn); } else st.append(im(o.left),btn,im(o.right));
  const map=screen.querySelector(".kfMap"); if(map) st.insertAdjacentElement("afterend",map);
}

/* ================= 場景佈置（自畫 SVG）================= */
const ART="/assets/art/", Q=".webp?v=20261227b", art=n=>`url(${ART}${n}${Q})`;
// 有 3D 圖嘅佈置
const PROP=new Set("tree pine snowpine palm bush flower tulip mushroom cactus rock crystal volcano house umbrella snowman lamp balloon".split(" "));
/* 手繪背景：天空遠景 + 地面；horizon = 地平線喺由上數落嚟幾多 % */
function backdrop(box, name, horizon){
  box.querySelectorAll(":scope > .kfBack, :scope > .kfFloor").forEach(e=>e.remove());
  const b=mk("kfBack"), f=mk("kfFloor"); b.style.height=horizon+"%"; f.style.height=(100-horizon)+"%"; b.style.backgroundImage=art("back-"+name); f.style.backgroundImage=art("floor-"+name); box.prepend(b,f);
}
// 開始畫面時預先載入，入到遊戲唔會閃
function preload(names){ const go=()=>names.forEach(n=>{ new Image().src=ART+n+Q; }); document.readyState==="complete"?setTimeout(go,300):addEventListener("load",()=>setTimeout(go,300)); }
/* 結算畫面：彩帶標題 + 角色 + 光芒 */
function endSkin(screen, o){
  played();   // 輸咗都算玩過
  screen.classList.add("kfEnd"); screen.classList.toggle("lose",!!o.lose); screen.querySelectorAll(":scope > .kfRays, :scope > .kfRibbon, :scope > .kfHero").forEach(e=>e.remove());
  screen.querySelectorAll(".endEmoji,#resultEmoji,.stitle,.endTitle").forEach(e=>e.style.display="none");
  const r=mk("kfRays"), t=mk("kfRibbon"), h=mk("kfHero",`<img src="${ART}${o.img.includes("/")?o.img:"spr-"+o.img}${Q}" alt=""><span>${o.lose?"💪":pic3("w-trophy")}</span>`); t.textContent=o.title; dress(h.querySelector("img"),o.img); screen.prepend(r,t,h);
}
/* items: [名, x%, bottom%, 高vmin, 動作?]；名唔喺 PROP 又唔喺 SC_EMO 就當 emoji。全部用 3D 圖（原稿 assets/art/src/3d/words.py） */
const SC_EMO={ "🦋":"w-butterfly", "🦀":"w-crab", "🦉":"w-owl", "🦇":"prop-bat", "🐚":"prop-shell", "🌟":"star", "🛸":"w-flying-saucer", "🦄":"w-unicorn" };
const scSrc=n=>PROP.has(n)?ART+"3d/prop-"+n+".webp?v=1":SC_EMO[n]?ART+"3d/"+SC_EMO[n]+".webp?v=2":"";
// 開始畫面靜靜預載佈置圖
const warmScenes=S=>setTimeout(()=>new Set(S.flat().map(p=>p[0])).forEach(n=>{ const u=scSrc(n); if(u) new Image().src=u; }),1200);
function scene(box, before, items, o){
  box.querySelectorAll(":scope > .kfScene").forEach(e=>e.remove());
  const el=mk("kfScene"+(o&&o.roll?" roll":"")); const half=o&&o.roll;
  mk("kfLight","",el);
  (half?[0,1]:[0]).forEach(k=>items.forEach(([n,x,b,h,mv],i)=>{
    const p=document.createElement("i"); const u=scSrc(n); if(u) p.innerHTML=`<img src="${u}" alt="">`; else { p.textContent=n; p.style.fontSize=h*.86+"vmin"; p.style.lineHeight=h+"vmin"; p.style.fontStyle="normal"; }
    p.className = mv || (/tree|pine|palm|flower|tulip|bush/.test(n)?"sway":""); p.style.transform="translateX(-50%)";
    p.style.left=(half?(x+100*k)/2:x)+"%"; p.style.bottom=b+"%"; p.style.height=h+"vmin"; p.style.animationDelay=(-(i*.73)%4)+"s"; el.appendChild(p); }));
  box.insertBefore(el,before||null); return el;
}

/* ================= 貼紙簿 ================= */
const PAGES = [
  { id:"literacy", zh:"識字小戰士", items:[["🦊","狐狸","fox"],["🐼","熊貓","panda"],["🐨","樹熊","koala"],["🦁","獅子","lion"],["🦒","長頸鹿","giraffe"],["🦓","斑馬","zebra"],["🐘","大笨象","elephant"],["🦄","獨角獸","unicorn"]] },
  { id:"write", zh:"寫字魔法師", items:[["🪄","魔法棒","magic wand"],["🖍️","蠟筆","crayon"],["📖","魔法書","spell book"],["🖌️","毛筆","brush"],["📏","間尺","ruler"],["🧽","擦膠","eraser"],["🖋️","墨水","ink"],["🎒","書包","school bag"]] },
  { id:"build", zh:"拼字工場", items:[["🔨","錘仔","hammer"],["🔧","士巴拿","spanner"],["🪛","螺絲批","screwdriver"],["🧰","工具箱","toolbox"],["⛑️","安全帽","safety helmet"],["🧲","磁石","magnet"],["🏗️","天秤","crane"],["🏭","工廠","factory"]] },
  { id:"math", zh:"加減大冒險", items:[["👑","皇冠","crown"],["💎","鑽石","diamond"],["🏅","獎牌","medal"],["🔮","水晶球","crystal ball"],["🎈","氣球","balloon"],["🌟","星星","star"],["🏰","城堡","castle"],["🐲","小龍","dragon"]] },
  { id:"feed", zh:"餵餵小怪獸", items:[["🧑‍🍳","廚師怪獸","chef monster"],["😴","瞓覺怪獸","sleepy monster"],["🥳","生日怪獸","birthday monster"],["🐣","怪獸蛋","monster egg"],["🍨","雪糕怪獸","ice cream monster"],["🤿","游水怪獸","swimming monster"],["⛄","冬天怪獸","winter monster"],["🤴","怪獸國王","monster king"]] },
  { id:"english", zh:"英文大擂台", items:[["🥊","拳套","boxing glove"],["⚽","足球","football"],["🏀","籃球","basketball"],["🎸","結他","guitar"],["🥁","鼓","drum"],["🎺","喇叭","trumpet"],["🎨","顏料","paint"],["🏆","獎盃","trophy"]] },
  { id:"phonics", zh:"拼音小火箭", items:[["🪐","行星","planet"],["👽","外星人","alien"],["🛰️","人造衛星","satellite"],["🔭","望遠鏡","telescope"],["☄️","彗星","comet"],["🌍","地球","earth"],["🧑‍🚀","太空頭盔","space helmet"],["🚙","月球車","moon car"]] },
  { id:"castle", zh:"守城小英雄", items:[["🐙","八爪魚","octopus"],["🐳","鯨魚","whale"],["🐬","海豚","dolphin"],["🦀","螃蟹","crab"],["🐠","熱帶魚","fish"],["🐢","海龜","turtle"],["🦕","長頸龍","dinosaur"],["🦖","暴龍","T rex"]] },
  { id:"train", zh:"小火車排排坐", items:[["🚀","火箭","rocket"],["🚁","直升機","helicopter"],["🚒","消防車","fire engine"],["🚓","警車","police car"],["🚜","拖拉機","tractor"],["⛵","帆船","sailing boat"],["🎡","摩天輪","ferris wheel"],["🛸","飛碟","flying saucer"]] },
  { id:"shop", zh:"小小超市", items:[["🍦","雪糕","ice cream"],["🍰","蛋糕","cake"],["🥛","牛奶","milk"],["🍞","麵包","bread"],["🍓","士多啤梨","strawberry"],["🍍","菠蘿","pineapple"],["🍉","西瓜","watermelon"],["🤖","機械人","robot"]] },
];
/* 貼紙 3D 圖：emoji 仍然係 localStorage 入面嘅記號（唔好改，改咗小朋友會唔見貼紙），畫面就出圖。預設檔名 w-英文名 */
const STK_IMG = { "🌟":"star", "🏰":"stk-castle", "🐠":"w-fish", "⛵":"w-boat" };
const stkSrc=e=>{ const it=PAGES.flatMap(p=>p.items).find(i=>i[0]===e); return `${ART}3d/${STK_IMG[e]||"w-"+it[2].toLowerCase().replace(/ /g,"-")}.webp?v=${/monster/.test(it[2])?3:2}`; };
const stkImg=e=>`<img src="${stkSrc(e)}" alt="" draggable="false" loading="lazy">`;
const TOTAL = PAGES.reduce((s,p)=>s+p.items.length,0);
function owned(){ try{ const a=JSON.parse(store.get("wg_stickers")||"[]"); return Array.isArray(a)?a:[]; }catch(e){ return []; } }
function pageCount(id){ const s=new Set(owned()), p=PAGES.find(p=>p.id===id); return p?p.items.filter(([e])=>s.has(e)).length:0; }
const books=[]; const paintBooks=()=>books.forEach(f=>f());

/* ================= 衣櫃 =================
   [id, 中文, 英文, 要幾多張貼紙]。圖：3d/n-cover-idle-id.webp、n-cover-win-id.webp（原稿 girl2.py）；未換新女仔嘅遊戲用舊圖 of-id-*。著緊邊件存喺 wg_outfit */
const FITS=[["0","平時裝","my jacket",0],["chef","廚師","chef",0],["fire","消防員","firefighter",2],["princess","公主","princess",4],["doctor","醫生","doctor",7],["pirate","海盜","pirate",11],["space","太空人","astronaut",16],["hero","超級英雄","superhero",22],["wizard","魔法師","wizard",30]];
const fitSrc=(id,pose)=>`${ART}3d/n-cover-${pose||"idle"}-${id}.webp?v=1`;
const fit=()=>{ const id=store.get("wg_outfit"), f=FITS.find(f=>f[0]===id); return f&&owned().length>=f[3]?id:"0"; };
const SHOT={ chef:"🍕", fire:"💦", princess:"💖", doctor:"❤️", pirate:"⚓", space:"🚀", hero:"⚡", wizard:"🔮" }, shot=()=>SHOT[fit()]||"";   // 每套衫自己嘅招式
// 答錯嘅字：隔一題就再問（以前放隊尾，一場未完都輪唔到）
const again=(queue,pool,item)=>{ if(queue.length<2) queue.push(...pool.filter(p=>p[0]!==item[0]).sort(()=>Math.random()-.5)); queue.splice(1,0,item); };
const DRESS={ "3d/runner":"~idle","3d/kung":"~idle","3d/hero-win":"~win","3d/kung-win":"~win","3d/hero-retry":"~idle","3d/kung-retry":"~idle",   // ~ = 舊女仔 of-*（嗰個遊戲仲未換新女仔）
  "3d/n-cover-idle-0":"idle","3d/n-cover-win-0":"win","3d/n-main":"@n-cover-idle","3d/n-main-win":"@n-cover-win","3d/n-main-retry":"@n-cover-idle","3d/castle-girl":"@castle-girl","3d/castle-win":"@castle-win","3d/train":"@train" };   // @ = 成幅合成圖：3d/名-衫.webp
/* 將角色圖換成著緊嗰件衫；冇換衫就用返原圖 */
function dress(img, name){ if(!DRESS[name]) return; img.dataset.fit=DRESS[name]; img.dataset.base=img.src; paintFit(img); }
function paintFit(img){ const id=fit(), p=img.dataset.fit; img.src=id==="0"?img.dataset.base:p[0]==="~"?`${ART}3d/of-${id}-${p.slice(1)}.webp?v=1`:p[0]==="@"?`${ART}3d/${p.slice(1)}-${id}.webp?v=1`:fitSrc(id,p); }
function wear(id){ store.set("wg_outfit",id); document.querySelectorAll("img[data-fit]").forEach(paintFit); }
/* 新衫！自動著上身 */
function newFit(f, en){ return new Promise(res=>{
  const el=mk("kfOver",`<div class="rays"></div>`,document.body), h=mk("kfTitle","",el), im=new Image(); im.className="kfNew"; im.alt=""; im.src=fitSrc(f[0],"win"); el.appendChild(im);
  h.textContent=en?"New costume: "+f[2]+"!":"有新衫："+f[1]+"！"; wear(f[0]); jingle([523,659,784,1047,1319,1568],.09); confetti(50); say(en?"You got a new costume! "+f[2]:"有新衫呀！"+f[1],en?"en":"zh");
  let done=false; const close=()=>{ if(done) return; done=true; el.remove(); res(); }; setTimeout(()=>el.addEventListener("click",close),900); setTimeout(close,4200); }); }
function openFits(){
  const n=owned().length, el=mk("kfFit","",document.body); el.setAttribute("role","dialog"); el.setAttribute("aria-label","我的衣櫃"); let cur=fit(), t=0, tap=0;
  el.innerHTML=`<div class="stage"><span class="nm"></span><img alt="" draggable="false"></div><div class="side"><div class="grid">`+FITS.map(f=>`<button data-id="${f[0]}" class="${n>=f[3]?"":"lock"}" aria-label="${f[1]}${n>=f[3]?"":"（要 "+f[3]+" 張貼紙）"}"><img src="${fitSrc(f[0])}" alt="" draggable="false">${n>=f[3]?"":`<b>📒 ${n}/${f[3]}</b>`}</button>`).join("")+`</div></div><button class="kfX" aria-label="關閉">✕</button>`;
  const big=el.querySelector(".stage img"), nm=el.querySelector(".nm");
  const paint=()=>{ const f=FITS.find(f=>f[0]===cur); nm.textContent=f[1]; big.src=fitSrc(cur); el.querySelectorAll(".grid button").forEach(b=>b.classList.toggle("on",b.dataset.id===cur)); };
  const cheer=()=>{ clearTimeout(t); big.src=fitSrc(cur,"win"); big.classList.remove("pop"); void big.offsetWidth; big.classList.add("pop"); t=setTimeout(()=>{ big.src=fitSrc(cur); },1500); };
  el.addEventListener("click",ev=>{
    if(ev.target.closest(".kfX")){ clearTimeout(t); el.remove(); return; }
    const f=FITS.find(f=>f[0]===cur);
    if(ev.target===big){ cheer(); jingle([659,880],.08); say(++tap%2?f[2]:f[1],tap%2?"en":"zh"); return; }     // 撳個女仔：英文、中文輪住讀
    const b=ev.target.closest(".grid button"); if(!b) return; const g=FITS.find(f=>f[0]===b.dataset.id);
    if(n<g[3]){ b.classList.remove("no"); void b.offsetWidth; b.classList.add("no"); jingle([330,262],.1); say("再儲"+(g[3]-n)+"張貼紙，就有"+g[1]+"啦！"); return; }
    cur=g[0]; tap=0; wear(cur); paint(); cheer(); jingle([523,659,784,1047],.07); confetti(18); say(g[1]); });
  say("揀件衫著啦！");
  paint(); FITS.forEach(f=>{ if(n>=f[3]) new Image().src=fitSrc(f[0],"win"); }); el.querySelector(".kfX").focus({preventScroll:true});
}

/* ================= 今日任務 =================
   每日玩 3 個唔同遊戲（過一關就算）就有份禮物擺入「我的房間」。冇連續日數，漏咗一日唔會失去任何嘢。
   wg_day = {d:日子, g:[玩過嘅遊戲資料夾名], got:今日攞咗嘅禮物}；wg_gifts = [禮物 id]。id 唔好改，改咗小朋友會唔見禮物 */
const NEED=3, GIFTS=[["telephone","電話","telephone"],["watch","手錶","watch"],["chair","凳仔","chair"],["blocks","積木","blocks"],["steam-train","蒸汽火車","steam train"],["plane","飛機","plane"],["bicycle","單車","bicycle"],["kite","風箏","kite"],["rainbow","彩虹","rainbow"],["snowman","雪人","snowman","prop"],
  ["penguin","企鵝","penguin"],["owl","貓頭鷹","owl"],["snail","蝸牛","snail"],["butterfly","蝴蝶","butterfly"],["queen","皇后","queen"],["bath","浴缸","bath"],["top-hat","高帽","top hat"],["tulip","鬱金香","tulip","prop"],["cactus","仙人掌","cactus","prop"],["mushroom","蘑菇","mushroom","prop"],
  ["school","學校","school"],["tram","電車","tram"],["monkey","馬騮","monkey"],["bird","雀仔","bird"],["tiger","老虎","tiger"],["mouse","老鼠","mouse"],["chick","雞仔","chick"],["word-machine","拼字機","word machine"],["house","小屋","house","prop"],["sheep","綿羊","sheep"]];
const giftSrc=k=>{ const g=GIFTS.find(g=>g[0]===k); return `${ART}3d/${g&&g[3]||"w"}-${k}.webp?v=${g&&g[3]?1:2}`; };
const today=()=>{ const d=new Date(), z=n=>String(n).padStart(2,"0"); return d.getFullYear()+"-"+z(d.getMonth()+1)+"-"+z(d.getDate()); };
const readJ=k=>{ try{ return JSON.parse(store.get(k)); }catch(e){ return null; } };
function day(){ const r=readJ("wg_day"), t=today(); return r&&r.d===t&&Array.isArray(r.g)?{ d:t, g:r.g.filter(x=>typeof x==="string"), got:r.got||"" }:{ d:t, g:[], got:"" }; }
function gifts(){ const a=readJ("wg_gifts"); return Array.isArray(a)?GIFTS.map(g=>g[0]).filter(k=>a.includes(k)):[]; }
// 過咗一關就叫一次；同一個遊戲一日只計一次
function played(){
  const m=location.pathname.match(/\/games\/([\w-]+)\//), s=day(); if(!m||s.g.includes(m[1])||s.g.length>=NEED) return;
  s.g.push(m[1]); store.set("wg_day",JSON.stringify(s)); const n=s.g.length;
  const t=mk("kfDay",pic3("w-gift")+Array.from({length:NEED},(_,i)=>`<i class="${i<n?"on":""}">${pic3("star")}</i>`).join("")+(n>=NEED?"<b>返主頁開禮物！</b>":""),document.body); t.setAttribute("role","status"); t.setAttribute("aria-label",`今日任務 ${n}/${NEED}`); setTimeout(()=>t.remove(),n>=NEED?6000:4200);
}
/* 主頁開任務禮物。先儲存，再播動畫：中途閂咗都唔會唔見 */
function openGift(){
  const s=day(); if(s.g.length<NEED||s.got) return Promise.resolve(null);
  const have=gifts(), left=GIFTS.filter(g=>!have.includes(g[0]));
  if(!left.length){ s.got="sticker"; store.set("wg_day",JSON.stringify(s)); return award(""); }   // 30 樣齊晒就送貼紙
  const g=pick(left); have.push(g[0]); s.got=g[0]; store.set("wg_gifts",JSON.stringify(have)); store.set("wg_day",JSON.stringify(s)); new Image().src=giftSrc(g[0]);
  return new Promise(res=>{
    const el=mk("kfOver",`<div class="rays"></div>`,document.body), h=mk("kfTitle","",el), b=document.createElement("button"); el.setAttribute("role","dialog"); el.setAttribute("aria-label","今日任務禮物"); h.textContent="任務完成！";
    b.className="kfGift"; b.innerHTML=`<img src="${ART}3d/w-gift.webp?v=2" alt="" draggable="false">`; b.setAttribute("aria-label","撳開份禮物"); el.appendChild(b); b.focus({preventScroll:true}); jingle([659,784,988],.1); say("任務完成！撳開份禮物！"); let opened=false;
    const open=()=>{ if(opened) return; opened=true; const k=mk("kfStk big","",null); k.innerHTML=`<img src="${giftSrc(g[0])}" alt="">`; b.replaceWith(k); h.textContent=g[1]+"！"; jingle([523,659,784,1047,1319,1568],.08); confetti(60); say("送畀你："+g[1]+"！擺入房間啦");
      const r=mk("kfGo",`<a href="/games/supermarket/#room">${pic3("w-bear")}擺入房間</a><button aria-label="關閉">✕</button>`,el); r.querySelector("button").addEventListener("click",()=>{ el.remove(); res(g[0]); }); };
    b.addEventListener("click",open); setTimeout(open,6000);
  });
}

/* 開禮物攞貼紙。先攞呢隻遊戲嗰頁，齊咗先攞其他頁 */
function award(id, o){
  played();
  const en=o&&o.lang==="en", have=owned(), set=new Set(have);
  const left=p=>p.items.filter(([e])=>!set.has(e));
  const mine=left(PAGES.find(p=>p.id===id)||PAGES[0]), rest=PAGES.flatMap(left);
  const got = mine.length ? mine[0] : rest.length ? pick(rest) : null;
  if(got){ have.push(got[0]); store.set("wg_stickers",JSON.stringify(have)); paintBooks(); }
  return new Promise(res=>{
    if(got) new Image().src=stkSrc(got[0]);   // 開禮物之前預先載入
    const el=mk("kfOver",`<div class="rays"></div>`,document.body);
    const h=mk("kfTitle","",el); h.textContent = en?"Tap the present!":"撳開份禮物！";
    const g=document.createElement("button"); g.className="kfGift"; g.innerHTML=`<img src="${ART}3d/w-gift.webp?v=2" alt="" draggable="false">`; g.setAttribute("aria-label",h.textContent); el.appendChild(g);
    jingle([659,784,988],.1); say(h.textContent,en?"en":"zh");
    let opened=false, done=false;
    const gift=got&&FITS.find(f=>f[3]===have.length);   // 儲夠貼紙有新衫
    if(gift) new Image().src=fitSrc(gift[0],"win");
    function close(){ if(done) return; done=true; el.remove(); gift?newFit(gift,en).then(()=>res(got)):res(got); }
    function open(){ if(opened) return; opened=true;
      const stk=mk("kfStk big","",null); stk.innerHTML=got?stkImg(got[0]).replace(' loading="lazy"',""):`<img src="${ART}3d/w-trophy.webp?v=2" alt="">`; g.replaceWith(stk);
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
  el.innerHTML=`<div class="kfHead"><h2>📒 我的貼紙簿 ${set.size}/${TOTAL}</h2><button class="kfX" aria-label="關閉">✕</button></div>`+
    PAGES.map(p=>`<section><h3><span>${p.zh}</span><span>${pageCount(p.id)}/${p.items.length}</span></h3><div class="kfGrid">`+
      p.items.map(([e,zh,en])=>`<button ${set.has(e)?`data-zh="${zh}" data-en="${en}" aria-label="${zh}"`:`disabled aria-label="未攞到"`}><span class="${set.has(e)?"kfStk":""}">${stkImg(e)}</span></button>`).join("")+`</div></section>`).join("");
  el.addEventListener("click",ev=>{
    if(ev.target.closest(".kfX")){ el.remove(); return; }
    const b=ev.target.closest("[data-zh]"); if(b){ const i=b._n=(b._n||0)+1; say(i%2?b.dataset.zh:b.dataset.en, i%2?"zh":"en"); }   // 撳一下中文，再撳英文
  });
  el.querySelector(".kfX").focus({preventScroll:true});
}
function bookButton(parent){
  const b=document.createElement("button"); b.className="kfBtn kfBook"; b.setAttribute("aria-label","打開貼紙簿"); parent.appendChild(b);
  const paint=()=>{ b.innerHTML=pic3("star")+`<span>${owned().length}/${TOTAL}</span>`; }; books.push(paint); paint(); b.addEventListener("click",openBook); return b;
}

window.KidFun={ pic3, hearts, flagPic, stars, music, jingle, banner, flash, shake, confetti, tickle, streak, reach, reached, levelMap, cover, scene, warmScenes, backdrop, art, preload, endSkin, award, stkSrc, openBook, openFits, dress, fit, shot, again, bookButton, owned, pageCount, PAGES, TOTAL, say, played, day, gifts, openGift, giftSrc, GIFTS, NEED };
})();
