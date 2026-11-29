"""The single-page Studio UI (HTML + CSS + vanilla JS). Served by server.py at '/'."""

PAGE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trinetra Studio</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Crect width='24' height='24' rx='6' fill='%232B2B2E'/%3E%3Cpath d='M12 4.5 19.5 12 12 19.5 4.5 12z' fill='%23F2C14E'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root{--char:#2B2B2E;--deep:#232326;--panel:#303034;--line:#3B3B40;--purple:#6B5B7B;--plt:#9C8BB0;--gold:#F2C14E;
--ink:#EFE9DD;--mute:#9A96A0;--faint:#6E6A74;--crit:#E5654F;--ok:#7FB58A;
--display:'Anton',Impact,'Arial Narrow Bold',sans-serif;--body:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif;--mono:'JetBrains Mono',ui-monospace,Menlo,monospace;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--char);color:var(--ink);font-family:var(--body);font-size:14px;-webkit-font-smoothing:antialiased}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;opacity:.07;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.page{position:relative;z-index:1;max-width:1220px;margin:0 auto;padding:0 40px 70px}
.D{font-family:var(--display);text-transform:uppercase;letter-spacing:.3px}
nav{display:flex;align-items:center;gap:26px;padding:24px 0 16px;position:sticky;top:0;background:linear-gradient(var(--char) 75%,transparent);z-index:5}
.brand{display:flex;align-items:center;gap:10px;font-family:var(--display);font-size:21px;letter-spacing:1.2px;text-transform:uppercase}
.brand i{width:11px;height:11px;background:var(--gold);transform:rotate(45deg)}
.brand small{font-family:var(--body);font-size:11px;letter-spacing:2px;color:var(--mute);font-weight:600}
.tabs{display:flex;gap:24px;margin-left:auto}
.tab{color:var(--mute);font-size:13px;font-weight:500;cursor:pointer;padding:6px 0;position:relative}
.tab:hover,.tab.on{color:var(--ink)}
.tab.on::after{content:"";position:absolute;left:50%;bottom:-6px;width:5px;height:5px;border-radius:50%;background:var(--gold);transform:translateX(-50%)}
.pill{background:var(--gold);color:#1d1d1f;border:0;border-radius:999px;padding:11px 20px;font-weight:700;font-size:13px;font-family:var(--body);cursor:pointer;white-space:nowrap;transition:filter .15s,transform .1s}
.pill:hover{filter:brightness(1.07)}.pill:active{transform:scale(.97)}
.pill.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
.pill.ghost:hover{border-color:var(--plt)}
.pill.danger{background:var(--crit);color:#fff}
.pill:disabled{opacity:.4;cursor:not-allowed}
.view{display:none}.view.on{display:block;animation:fade .25s ease}
@keyframes fade{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.hero{padding:18px 0 26px}
h1.big{font-family:var(--display);text-transform:uppercase;line-height:.95;margin:0;font-size:clamp(56px,7.5vw,104px)}
h1.big .a{color:var(--purple);display:block}h1.big .b{color:var(--gold);display:block;margin-top:4px}
.lead{color:#d6d0c5;font-size:16px;line-height:1.6;max-width:640px;margin-top:16px}
.lbl{font-size:10.5px;letter-spacing:2px;text-transform:uppercase;color:var(--gold);font-weight:700;margin-bottom:10px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.card{background:var(--deep);border:1px solid var(--line);border-radius:14px;padding:22px}
.card h3{font-family:var(--display);text-transform:uppercase;font-size:24px;margin:2px 0 6px;font-weight:400}
.card p{color:var(--mute);line-height:1.55;margin:0 0 14px;font-size:13px}
.card .k{font-family:var(--display);color:var(--gold);font-size:13px;letter-spacing:2px}
input.in{width:100%;background:var(--char);border:1px solid var(--line);border-radius:10px;color:var(--ink);padding:11px 13px;font-size:13px;font-family:var(--mono);outline:none;margin-bottom:10px}
input.in:focus{border-color:var(--plt)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:-2px 0 12px}
.chip{border:1px solid var(--line);border-radius:999px;padding:5px 11px;font-size:11.5px;color:var(--mute);cursor:pointer;font-family:var(--mono)}
.chip:hover{border-color:var(--gold);color:var(--gold)}
.err{color:var(--crit);font-size:12.5px;margin-top:8px;min-height:16px}
/* live scan */
.live{display:none;margin-top:26px;background:var(--deep);border:1px solid var(--line);border-radius:16px;padding:24px}
.live.on{display:block;animation:fade .3s ease}
.livehead{display:flex;align-items:flex-start;gap:24px}
.livehead .t{flex:1}
.stage{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:var(--mute);font-weight:600}
.target{font-family:var(--mono);font-size:13px;color:var(--ink);margin-top:6px;word-break:break-all}
.scorebox{text-align:center;min-width:150px}
.disc{width:130px;height:130px;margin:0 auto;border-radius:50%;background:var(--gold);color:#2B2B2E;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 0 50px 10px rgba(242,193,78,.35);transition:background .4s,box-shadow .4s}
.disc .n{font-family:var(--display);font-size:56px;line-height:1}.disc .u{font-size:9.5px;font-weight:700;letter-spacing:1.6px}
.disc.bad{background:var(--crit);box-shadow:0 0 50px 10px rgba(229,101,79,.35);color:#fff}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(54px,1fr));gap:6px;margin:20px 0 6px}
.tile{height:42px;border-radius:7px;background:#2a2a2e;border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-family:var(--display);font-size:13px;color:var(--faint);letter-spacing:.5px;transition:all .25s;position:relative}
.tile.run{border-color:var(--plt);color:var(--ink);box-shadow:0 0 0 2px rgba(156,139,176,.25)}
.tile.clean{background:#26302a;border-color:#355040;color:var(--ok)}
.tile.hit{background:var(--gold);border-color:var(--gold);color:#2B2B2E;animation:pop .35s ease}
.tile.hit.CRITICAL{background:var(--crit);border-color:var(--crit);color:#fff}
@keyframes pop{0%{transform:scale(.7)}60%{transform:scale(1.12)}100%{transform:scale(1)}}
.legend{display:flex;gap:18px;font-size:11px;color:var(--mute);margin-bottom:14px}
.legend span::before{content:"";display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px;vertical-align:-1px;background:var(--c)}
.hits{display:flex;flex-direction:column;gap:8px;max-height:330px;overflow:auto}
.hit{background:var(--char);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:8px;padding:10px 14px;animation:fade .3s ease}
.hit.CRITICAL{border-left-color:var(--crit)}
.hit b{font-weight:600}.hit .m{font-family:var(--mono);font-size:11.5px;color:var(--mute);margin-top:4px;word-break:break-word}
.hit .s{font-size:10px;letter-spacing:1.4px;font-weight:700;margin-right:8px}
.done{display:none;gap:10px;margin-top:18px;align-items:center;flex-wrap:wrap}.done.on{display:flex}
.fixbox{margin-top:18px}
.diff{background:#1b1b1e;border:1px solid var(--line);border-radius:12px;padding:12px 16px;font-family:var(--mono);font-size:12px;line-height:1.6;max-height:300px;overflow:auto}
.diff .f{color:var(--plt);margin-top:8px}.diff .f:first-child{margin-top:0}
.diff .del{color:#f0a698;background:rgba(229,101,79,.10);white-space:pre-wrap;word-break:break-word}
.diff .add{color:#a8d8b2;background:rgba(127,181,138,.10);white-space:pre-wrap;word-break:break-word}
.jump{display:flex;align-items:center;gap:18px;margin:14px 0 6px;flex-wrap:wrap}
.jump .n{font-family:var(--display);font-size:64px;line-height:1}
.jump .arrow{font-size:30px;color:var(--mute)}
.done .sum{color:var(--mute);font-size:13px;margin-right:auto}
/* attack lab */
.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.dot{width:10px;height:10px;border-radius:50%;background:var(--faint);display:inline-block}
.dot.on{background:var(--ok);box-shadow:0 0 10px var(--ok)}
.holes{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:16px}
.hole{background:var(--deep);border:1px solid var(--line);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:6px;text-decoration:none;color:var(--ink);transition:border-color .15s,transform .15s}
.hole:hover{border-color:var(--gold);transform:translateY(-2px)}
.hole .u{font-family:var(--mono);font-size:11.5px;color:var(--gold);word-break:break-all}
.hole .d{font-size:12.5px;color:var(--mute);line-height:1.5}
.hole.off{opacity:.35;pointer-events:none}
.section{margin-top:34px}
/* terminal */
.term{background:#1b1b1e;border:1px solid var(--line);border-radius:12px;padding:16px 18px;font-family:var(--mono);font-size:12.5px;line-height:1.65;color:#d8d2c6;min-height:260px;white-space:pre-wrap;word-break:break-word}
.term .p{color:var(--gold)}.term .x{color:var(--crit)}.term .g{color:var(--ok)}.term .c{color:var(--faint)}
.steps{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}
.badge{display:inline-block;padding:6px 14px;border-radius:999px;font-family:var(--display);font-size:18px;letter-spacing:1px}
.badge.blk{background:var(--crit);color:#fff}.badge.ok{background:var(--ok);color:#1d1d1f}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}
/* third eye */
.feed{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.fe{background:var(--deep);border:1px solid var(--line);border-radius:12px;padding:16px;position:relative}
.fe .id{font-family:var(--mono);font-size:11px;color:var(--faint)}
.fe .ti{font-weight:600;margin:6px 0;line-height:1.4}
.fe .st{font-size:11px;color:var(--mute)}
.verdict{margin-top:10px;font-size:12px;font-weight:600;min-height:18px}
.verdict.new{color:var(--gold)}.verdict.skip{color:var(--faint)}
.fe.new{border-color:var(--gold);box-shadow:0 0 0 1px var(--gold)}
pre.code{background:#1b1b1e;border:1px solid var(--line);border-radius:12px;padding:16px;font-family:var(--mono);font-size:11.5px;line-height:1.55;color:#d8d2c6;overflow:auto;max-height:340px;margin:0}
.counter{font-family:var(--display);font-size:64px;line-height:1;color:var(--gold)}
.counter.bump{animation:pop .5s ease}
/* history */
.chart{background:var(--deep);border:1px solid var(--line);border-radius:14px;padding:18px}
table{width:100%;border-collapse:collapse;margin-top:16px}
th{text-align:left;color:var(--faint);font-size:10px;text-transform:uppercase;letter-spacing:1.8px;font-weight:600;padding:10px 12px;border-bottom:1px solid var(--line)}
td{padding:11px 12px;border-bottom:1px solid #2E2E32;font-size:13px}
td.m{font-family:var(--mono);font-size:12px;color:var(--mute)}
/* library */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px;margin-top:14px}
.acard{background:var(--deep);border:1px solid var(--line);border-radius:12px;padding:13px 15px}
.acard .aid{font-family:var(--display);font-size:19px}
.acard .nm{font-size:12.5px;color:#d9d3c8;line-height:1.4;margin:4px 0}
.acard .meta{font-size:10px;letter-spacing:1.3px;text-transform:uppercase;color:var(--plt);font-weight:600}
.learned{background:var(--purple);color:var(--ink);font-size:9.5px;letter-spacing:1.2px;font-weight:700;padding:3px 8px;border-radius:999px;text-transform:uppercase;margin-left:8px;vertical-align:3px}
.sev{font-size:10px;font-weight:700;letter-spacing:1.3px}
footer{margin-top:50px;padding-top:18px;border-top:1px solid var(--line);display:flex;gap:50px;flex-wrap:wrap}
footer div{font-size:10px;letter-spacing:1.8px;text-transform:uppercase;color:var(--faint);font-weight:600;line-height:1.8}
@media(max-width:900px){.cards,.holes,.feed,.two{grid-template-columns:1fr}.page{padding:0 18px 50px}.tabs{gap:14px;overflow:auto}}
</style></head><body><div class="page">

<nav>
  <div class="brand"><i></i>Trinetra <small>Studio</small></div>
  <div class="tabs">
    <div class="tab on" data-v="scan">Scan</div>
    <div class="tab" data-v="attack">Attack lab</div>
    <div class="tab" data-v="wall">The wall</div>
    <div class="tab" data-v="eye">Third eye</div>
    <div class="tab" data-v="history">History</div>
    <div class="tab" data-v="library">Library</div>
  </div>
</nav>

<!-- ============ SCAN ============ -->
<section class="view on" id="v-scan">
  <div class="hero">
    <h1 class="big"><span class="a">Scan anything.</span><span class="b">One click.</span></h1>
    <div class="lead">Paste a GitHub link, pick a project on this laptop, or attack our demo shop. Trinetra runs <b id="nAstras">56</b> checks, reports only what it can <b style="color:var(--gold)">prove</b>, and fixes the simple ones for you.</div>
  </div>
  <div class="cards">
    <div class="card">
      <div class="k">01 · GITHUB</div><h3>Paste a link</h3>
      <p>Any public repository. Trinetra downloads it and reads every Python file.</p>
      <input class="in" id="ghUrl" placeholder="https://github.com/owner/repo">
      <button class="pill" onclick="startScan('github')">Scan repository</button>
      <div class="err" id="err-github"></div>
    </div>
    <div class="card">
      <div class="k">02 · THIS LAPTOP</div><h3>Pick a project</h3>
      <p>Projects found next to Trinetra — click one, or type any folder path.</p>
      <div class="chips" id="sibChips"></div>
      <input class="in" id="folder" placeholder="/Users/you/Downloads/my-project">
      <button class="pill" onclick="startScan('folder')">Scan folder</button>
      <div class="err" id="err-folder"></div>
    </div>
    <div class="card">
      <div class="k">03 · LIVE DEMO</div><h3>ChaiCart</h3>
      <p>Our deliberately broken tea shop. Starts it, attacks it live, and reads its code — both eyes at once.</p>
      <button class="pill" onclick="startScan('chaicart')">Attack + read ChaiCart</button>
      <div class="err" id="err-chaicart"></div>
    </div>
  </div>
  <div class="live" id="live-scan"></div>
</section>

<!-- ============ ATTACK LAB ============ -->
<section class="view" id="v-attack">
  <div class="hero">
    <h1 class="big"><span class="a">Break it</span><span class="b">yourself.</span></h1>
    <div class="lead">ChaiCart is a tea shop we built with real security holes. Start it, open the holes in your browser, then let the attack eye prove every one automatically.</div>
  </div>
  <div class="row">
    <span class="dot" id="ccDot"></span><span id="ccTxt" style="color:var(--mute)">ChaiCart is stopped</span>
    <button class="pill ghost" id="ccStart" onclick="chaicart('start')">Start ChaiCart</button>
    <button class="pill ghost" id="ccStop" onclick="chaicart('stop')">Stop</button>
  </div>
  <div class="section"><div class="lbl">Try the holes yourself — opens in a new tab</div>
    <div class="holes" id="holes"></div></div>
  <div class="section"><div class="lbl">Now let Trinetra find them</div>
    <button class="pill" style="font-size:15px;padding:14px 26px" onclick="startScan('chaicart','attack')">Unleash the attack eye</button>
    <div class="err" id="err-attack"></div>
    <div class="live" id="live-attack"></div></div>
</section>

<!-- ============ WALL ============ -->
<section class="view" id="v-wall">
  <div class="hero">
    <h1 class="big"><span class="a">Bugs don't</span><span class="b">come back.</span></h1>
    <div class="lead">The wall is a real git pre-commit hook. Once a project is armed, a commit that adds a High or Critical problem is refused before it ever reaches GitHub. Then Trinetra fixes it for you, and the commit goes through. This runs real <span style="font-family:var(--mono)">git</span> on a throwaway project.</div>
  </div>
  <div class="steps">
    <button class="pill ghost" onclick="wall('setup')">1 · Create a project &amp; arm it</button>
    <button class="pill danger" onclick="wall('bad')">2 · Commit a leaked API key</button>
    <button class="pill" onclick="wall('fix')">3 · Fix it for me</button>
    <button class="pill ghost" onclick="wall('again')">4 · Commit again</button>
    <span id="wallBadge"></span>
  </div>
  <div class="term" id="term"><span class="c"># click step 1 to begin</span></div>
</section>

<!-- ============ THIRD EYE ============ -->
<section class="view" id="v-eye">
  <div class="hero">
    <h1 class="big"><span class="a">It learns</span><span class="b">new attacks.</span></h1>
    <div class="lead">The third eye reads security disclosures, ignores ones that don't apply to your stack, skips attacks it already knows, and drafts a <b>new astra</b> for anything new. It is tested in a sandbox and goes live only after a human approves it.</div>
  </div>
  <div class="row" style="justify-content:space-between">
    <div class="row"><button class="pill" onclick="eyeRun()">1 · Read the security feed</button>
      <button class="pill ghost" onclick="eyeReset()">Reset demo</button></div>
    <div style="text-align:right"><div class="counter" id="libCount">56</div><div class="stage">astras in the library</div></div>
  </div>
  <div class="section"><div class="lbl">Disclosures in the feed</div><div class="feed" id="feed"></div></div>
  <div class="section" id="pendingBox" style="display:none">
    <div class="lbl">Drafted astra — waiting for review</div>
    <div class="two">
      <pre class="code" id="pendCode"></pre>
      <div>
        <div class="steps" style="margin-top:0">
          <button class="pill ghost" id="valBtn" onclick="eyeValidate()">2 · Test it in the sandbox</button>
          <button class="pill" id="appBtn" onclick="eyeApprove()" disabled>3 · Approve</button>
        </div>
        <div class="term" id="valTerm" style="min-height:180px"><span class="c"># the drafted code is quarantined in astras_pending/ until approved</span></div>
      </div>
    </div>
  </div>
</section>

<!-- ============ HISTORY ============ -->
<section class="view" id="v-history">
  <div class="hero">
    <h1 class="big"><span class="a">Every scan,</span><span class="b">remembered.</span></h1>
    <div class="lead">Each scan is saved to a local SQLite database, so you can watch a project's safety score improve as bugs get fixed.</div>
  </div>
  <div class="row" style="margin-bottom:14px"><div class="chips" id="histTargets" style="margin:0"></div>
    <button class="pill ghost" style="margin-left:auto" onclick="clearHistory()">Clear history</button></div>
  <div class="chart" id="chart"></div>
  <table><thead><tr><th>When</th><th>Target</th><th>Score</th><th>Proven</th><th>Checks run</th><th>Breakdown</th></tr></thead><tbody id="histRows"></tbody></table>
</section>

<!-- ============ LIBRARY ============ -->
<section class="view" id="v-library">
  <div class="hero">
    <h1 class="big"><span class="a">The</span><span class="b">library.</span></h1>
    <div class="lead">Every detector is one small Python file — an <i>astra</i>. Add a file, and Trinetra picks it up automatically.</div>
  </div>
  <div class="row"><input class="in" id="libQ" placeholder="search astras…" style="max-width:320px;margin:0" oninput="renderLib()">
    <div class="chips" style="margin:0"><span class="chip" onclick="libEye='all';renderLib()">all</span><span class="chip" onclick="libEye='attack';renderLib()">attack eye</span><span class="chip" onclick="libEye='code';renderLib()">code eye</span></div></div>
  <div class="grid" id="libGrid"></div>
</section>

<footer><div>Proves findings<br>Never guesses</div><div>Runs locally<br>127.0.0.1 only</div><div>Responsible use<br>Only targets you own or may test</div></footer>
</div>
<script>
const SEV={CRITICAL:"#E5654F",HIGH:"#F2C14E",MEDIUM:"#A08DB8",LOW:"#77737D"};
const W={CRITICAL:25,HIGH:18,MEDIUM:10,LOW:4};
let STATE={library:[],siblings:[],chaicart:false};
let libEye="all";
const $=id=>document.getElementById(id);
const esc=s=>(s??"").toString().replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function api(path,body){const r=await fetch(path,body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});return r.json();}

document.querySelectorAll(".tab").forEach(t=>t.onclick=()=>{
  document.querySelectorAll(".tab").forEach(x=>x.classList.remove("on"));t.classList.add("on");
  document.querySelectorAll(".view").forEach(v=>v.classList.remove("on"));$("v-"+t.dataset.v).classList.add("on");
  if(t.dataset.v==="history")loadHistory();if(t.dataset.v==="eye")loadFeed();if(t.dataset.v==="attack"||t.dataset.v==="library")refresh();
  window.scrollTo({top:0});
});

async function refresh(){
  STATE=await api("/api/state");
  $("nAstras").textContent=STATE.library.length;$("libCount").textContent=STATE.library.length;
  $("sibChips").innerHTML=STATE.siblings.length?STATE.siblings.map(s=>`<span class="chip" title="${esc(s.path)}" onclick="$('folder').value='${esc(s.path).replace(/'/g,"\\'")}';startScan('folder')">${esc(s.name)}</span>`).join(""):'<span style="color:var(--faint);font-size:12px">no projects found next to Trinetra</span>';
  setCC(STATE.chaicart);renderLib();
}
function setCC(on){STATE.chaicart=on;$("ccDot").classList.toggle("on",on);$("ccTxt").textContent=on?"ChaiCart is running on 127.0.0.1:5001":"ChaiCart is stopped";
  document.querySelectorAll(".hole").forEach(h=>h.classList.toggle("off",!on));}

const HOLES=[
 ["/greet?name={{7*7}}","Template injection","The page says Hi 49 — the server ran our maths."],
 ["/admin","Broken access control","Every user's API key, no login needed."],
 ["/.env","Exposed secrets file","The app's secret key, readable by anyone."],
 ["/search?q=<script>alert('Trinetra')<\/script>","Cross-site scripting","A popup appears: the site runs our JavaScript."],
 ["/crash?n=0","Verbose errors","A full error trace leaks the server's code."],
 ["/console","Debug console exposed","The Werkzeug debugger — the third eye learns this one."]];
$("holes").innerHTML=HOLES.map(h=>`<a class="hole off" target="_blank" href="http://127.0.0.1:5001${encodeURI(h[0])}"><b>${esc(h[1])}</b><span class="u">${esc(h[0])}</span><span class="d">${esc(h[2])}</span></a>`).join("");
async function chaicart(a){$("ccTxt").textContent=a==="start"?"starting…":"stopping…";const r=await api("/api/chaicart/"+a,{});setCC(r.running);}

/* ---------------- live scan ---------------- */
async function startScan(kind,mode){
  const errId=mode==="attack"?"err-attack":"err-"+kind;$(errId).textContent="";
  const body={kind,mode:mode||"full",value:kind==="github"?$("ghUrl").value:kind==="folder"?$("folder").value:""};
  if((kind==="github"||kind==="folder")&&!body.value.trim()){$(errId).textContent=kind==="github"?"paste a GitHub link first":"pick or type a folder first";return;}
  const r=await api("/api/scan",body);
  if(!r.ok){$(errId).textContent=r.error;return;}
  const box=mode==="attack"?$("live-attack"):$("live-scan");
  runLive(r.job,box);
}
function runLive(job,box){
  box.classList.add("on");
  box.innerHTML=`<div class="livehead"><div class="t"><div class="stage" data-r="stage">starting…</div><div class="target" data-r="target"></div>
   <div class="tiles" data-r="tiles"></div><div class="legend"><span style="--c:#2a2a2e">waiting</span><span style="--c:#9C8BB0">checking</span><span style="--c:#7FB58A">clean</span><span style="--c:#F2C14E">proven</span><span style="--c:#E5654F">proven · critical</span></div></div>
   <div class="scorebox"><div class="disc" data-r="disc"><div class="n" data-r="score">100</div><div class="u">SAFETY / 100</div></div>
   <div class="stage" style="margin-top:14px"><span data-r="proven">0</span> proven</div></div></div>
   <div class="lbl" style="margin-top:6px">Proven findings</div><div class="hits" data-r="hits"><div style="color:var(--faint);font-size:12.5px" data-r="nohits">nothing proven yet…</div></div>
   <div class="done" data-r="done"><span class="sum" data-r="sum"></span><button class="pill" data-r="fixbtn" style="display:none">Fix it for me</button><a class="pill ghost" data-r="rep" target="_blank">Open full report</a><button class="pill ghost" onclick="this.closest('.live').classList.remove('on')">Close</button></div>
   <div class="fixbox" data-r="fixbox"></div>`;
  const q=s=>box.querySelector(`[data-r="${s}"]`);
  box.scrollIntoView({behavior:"smooth",block:"start"});
  let shown=0,plan=null,score=100,proven=0,finished=null,info={};
  const queue=[];
  const timer=setInterval(async()=>{
    const j=await api("/api/job/"+job);
    q("target").textContent=j.target;
    q("stage").textContent=j.status==="error"?"error":j.stage==="cloning"?"downloading from GitHub…":j.stage==="starting ChaiCart"?"starting ChaiCart…":j.stage==="scanning"?`checking — ${j.plan.length} astras`:j.stage;
    if(!plan&&j.plan.length){plan=j.plan;j.plan.forEach(a=>info[a.id]=a);
      q("tiles").innerHTML=plan.map(a=>`<div class="tile" id="t-${job}-${a.id}" title="${esc(a.id+' — '+a.name)}">${a.id}</div>`).join("");}
    while(shown<j.events.length){queue.push(j.events[shown]);shown++;}
    if(j.status==="error"){clearInterval(timer);q("stage").innerHTML=`<span style="color:var(--crit)">${esc(j.error)}</span>`;}
    if(j.status==="done"){clearInterval(timer);finished=j;}
  },300);
  const anim=setInterval(()=>{
    const n=queue.length>40?3:1;
    for(let k=0;k<n&&queue.length;k++){
      const e=queue.shift();const a=info[e.id]||{};const t=document.getElementById(`t-${job}-${e.id}`);
      if(t){t.className="tile "+(e.proven?"hit "+a.sev:"clean");}
      const next=queue[0]&&document.getElementById(`t-${job}-${queue[0].id}`);if(next&&!next.classList.contains("hit"))next.classList.add("run");
      if(e.proven){proven++;score=Math.max(0,score-(W[a.sev]||5));
        q("nohits")&&q("nohits").remove();
        q("hits").insertAdjacentHTML("afterbegin",`<div class="hit ${a.sev}"><span class="s" style="color:${SEV[a.sev]}">${a.sev}</span><b>${esc(a.name)}</b> <span style="color:var(--faint);font-family:var(--mono);font-size:11px">${a.id} · ${esc(a.cwe)}</span><div class="m">${esc(e.evidence)}</div></div>`);}
      q("score").textContent=score;q("proven").textContent=proven;q("disc").classList.toggle("bad",score<50);
    }
    if(finished&&!queue.length){clearInterval(anim);
      q("stage").textContent="done";q("score").textContent=finished.score;
      q("sum").innerHTML=`<b style="color:var(--ink)">${finished.proven} proven</b> out of ${finished.plan.length} checks · safety score <b style="color:var(--gold)">${finished.score}/100</b>`;
      q("rep").href=finished.report;q("done").classList.add("on");
      if(finished.fixable&&finished.proven){const b=q("fixbtn");b.style.display="";b.onclick=()=>fixPlan(job,q("fixbox"),b);}
      if(finished.kind==="chaicart")refresh();}
  },70);
}

/* ---------------- wall ---------------- */
function termWrite(el,lines){el.innerHTML=lines.map(l=>{const s=esc(l);
  if(l.startsWith("$"))return `<span class="p">${s}</span>`;
  if(/blocked|BLOCK|✗|x Trinetra/i.test(l))return `<span class="x">${s}</span>`;
  if(/^\s*-\s/.test(l))return `<span class="x">${s}</span>`;
  if(/^\s*\+\s|clean|allowed|installed|re-scan|\[master|\[main/i.test(l))return `<span class="g">${s}</span>`;return s;}).join("\n");}
async function wall(a){
  $("term").innerHTML='<span class="c"># running…</span>';$("wallBadge").innerHTML="";
  const r=await api("/api/wall/"+a,{});termWrite($("term"),r.log);
  if(a==="fix"){$("wallBadge").innerHTML=r.ok?`<span class="badge ok">FIXED</span> <span style="color:var(--mute);margin-left:10px">score <b style="color:var(--crit)">${r.before}</b> → <b style="color:var(--ok)">${r.after}</b>/100 — now commit again</span>`:"";return;}
  if(a!=="setup")$("wallBadge").innerHTML=(r.blocked?'<span class="badge blk">COMMIT BLOCKED</span>':'<span class="badge ok">COMMIT ALLOWED</span>')+` <span style="color:var(--mute);margin-left:10px">project score now <b style="color:var(--gold)">${r.score}/100</b> — see History</span>`;
}

/* ---------------- fix it for me ---------------- */
async function fixPlan(job,box,btn){
  btn.disabled=true;box.innerHTML='<div class="stage">planning safe fixes…</div>';
  const r=await api("/api/fix/plan",{job});btn.disabled=false;
  if(!r.ok){box.innerHTML=`<div class="err">${esc(r.error)}</div>`;return;}
  if(!r.lines){box.innerHTML='<div class="stage" style="color:var(--mute)">No automatic fixes here: these findings need a human. Open the full report for how to fix each one.</div>';return;}
  const rows=r.plan.map(p=>`<div class="f">${esc(p.file)}</div>`+p.changes.map(c=>`<div class="del">${c.line}  - ${esc(c.before)}</div><div class="add">${c.line}  + ${esc(c.after)}</div>`).join("")).join("");
  box.innerHTML=`<div class="lbl">Safe fixes found: ${r.lines} line${r.lines>1?"s":""} in ${r.files} file${r.files>1?"s":""} (${r.astras.join(", ")})</div>
    <div class="diff">${rows}</div>
    <div class="row" style="margin-top:12px"><button class="pill" data-a="apply">Apply ${r.lines} fix${r.lines>1?"es":""}</button><button class="pill ghost" data-a="cancel">Cancel</button>
    <span style="color:var(--faint);font-size:12px">Only clear-cut patterns are fixed. Every fixed file is checked to still compile.</span></div>`;
  box.querySelector('[data-a=cancel]').onclick=()=>box.innerHTML="";
  box.querySelector('[data-a=apply]').onclick=async e=>{e.target.disabled=true;
    const a=await api("/api/fix/apply",{job});
    if(!a.ok){box.insertAdjacentHTML("beforeend",`<div class="err">${esc(a.error)}</div>`);return;}
    box.innerHTML=`<div class="lbl">Fixed and re-scanned</div><div class="jump"><span class="n" style="color:var(--crit)">${a.before}</span><span class="arrow">→</span><span class="n" style="color:${a.after>a.before?'var(--ok)':'var(--gold)'}">${a.after}</span><span style="color:var(--mute)">/100 · ${a.files_written} file${a.files_written!==1?"s":""} rewritten · proven ${a.proven_before} → ${a.proven_after}</span></div>
      <div class="stage" style="color:var(--mute);text-transform:none;letter-spacing:0;font-size:13px">${a.still_open.length?`Still open, needs a human: ${a.still_open.map(esc).join(", ")}. See the full report for how to fix each.`:"Every finding is fixed."}</div>
      <div class="row" style="margin-top:12px"><button class="pill ghost" data-a="undo">Undo fixes</button></div>`;
    box.querySelector('[data-a=undo]').onclick=async()=>{const u=await api("/api/fix/undo",{job});box.innerHTML=`<div class="stage">${u.ok?`undone: ${u.files_restored} file(s) restored, score back to ${u.score}/100`:esc(u.error)}</div>`;};
  };
}

/* ---------------- third eye ---------------- */
let PEND=null;
async function loadFeed(){const r=await api("/api/eye/feed");
  $("feed").innerHTML=r.entries.map(e=>`<div class="fe" id="fe-${e.id}"><div class="id">${esc(e.id)} · ${esc(e.severity)}</div><div class="ti">${esc(e.title)}</div><div class="st">stack: ${e.stack.map(esc).join(", ")}</div><div class="verdict" id="vd-${e.id}"></div></div>`).join("");
  showPending(r.pending);refresh();}
function showPending(p){PEND=p&&p.length?p[0]:null;$("pendingBox").style.display=PEND?"block":"none";
  if(PEND){$("pendCode").textContent=PEND.code;$("appBtn").disabled=true;}}
async function eyeRun(){
  document.querySelectorAll(".verdict").forEach(v=>{v.textContent="reading…";v.className="verdict"});
  const r=await api("/api/eye/run",{});let i=0;
  for(const x of r.results){await new Promise(s=>setTimeout(s,i++?650:300));
    const v=$("vd-"+x.feed);if(!v)continue;
    v.textContent=x.drafted?`✚ NEW — drafted astra ${x.astra}`:"· "+x.msg;v.className="verdict "+(x.drafted?"new":"skip");
    if(x.drafted)$("fe-"+x.feed).classList.add("new");}
  setTimeout(()=>{showPending(r.pending);if(PEND)$("pendingBox").scrollIntoView({behavior:"smooth"});},400);}
async function eyeValidate(){if(!PEND)return;$("valTerm").innerHTML='<span class="c"># starting sandbox…</span>';
  const r=await api("/api/eye/validate",{id:PEND.id});termWrite($("valTerm"),(r.steps||[r.msg]).map(s=>s.replace(/^✓/,"✓")));
  $("valTerm").innerHTML=$("valTerm").innerHTML.replace(/✓([^\n]*)/g,'<span class="g">✓$1</span>');
  $("appBtn").disabled=!r.ok;}
async function eyeApprove(){if(!PEND)return;const r=await api("/api/eye/approve",{id:PEND.id});
  if(r.ok){const c=$("libCount");c.textContent=r.library;c.classList.remove("bump");void c.offsetWidth;c.classList.add("bump");
    $("valTerm").innerHTML+=`\n<span class="g">✓ approved — ${esc(r.file)} is now live. Library: ${r.library} astras.</span>\n<span class="p">→ go to Scan and run ChaiCart again: it now finds one more problem.</span>`;
    $("appBtn").disabled=true;PEND=null;refresh();}}
async function eyeReset(){const r=await api("/api/eye/reset",{});$("pendingBox").style.display="none";loadFeed();}

/* ---------------- history ---------------- */
let HIST=[],HT=null;
async function loadHistory(){const r=await api("/api/history");HIST=r.scans;
  const targets=[...new Set(HIST.map(s=>s.target))];if(!HT||!targets.includes(HT))HT=targets[0]||null;
  $("histTargets").innerHTML=targets.map(t=>`<span class="chip" style="${t===HT?'border-color:var(--gold);color:var(--gold)':''}" onclick="HT='${esc(t).replace(/'/g,"\\'")}';loadHistory()">${esc(t.split('/').slice(-1)[0]||t)}</span>`).join("");
  drawChart(HIST.filter(s=>s.target===HT).reverse());
  $("histRows").innerHTML=HIST.length?HIST.map(s=>`<tr><td class="m">${new Date(s.ts*1000).toLocaleString()}</td><td class="m">${esc(s.target)}</td><td><b style="color:${s.score>=70?'var(--ok)':s.score>=40?'var(--gold)':'var(--crit)'}">${s.score}</b>/100</td><td>${s.proven}</td><td>${s.astras_run}</td><td class="m">${Object.entries(s.counts).map(([k,v])=>k[0]+k.slice(1).toLowerCase()+" "+v).join(" · ")||"—"}</td></tr>`).join(""):'<tr><td colspan="6" style="color:var(--faint);text-align:center;padding:30px">no scans yet — run one from the Scan tab</td></tr>';}
function drawChart(pts){const el=$("chart");if(!pts.length){el.innerHTML='<div style="color:var(--faint);text-align:center;padding:40px">no scans for this target yet</div>';return;}
  const w=1100,h=220,p=36;const xs=i=>p+(pts.length===1?(w-2*p)/2:i*(w-2*p)/(pts.length-1));const ys=v=>h-p-(v/100)*(h-2*p);
  let grid="";for(const v of [0,50,100])grid+=`<line x1="${p}" x2="${w-p}" y1="${ys(v)}" y2="${ys(v)}" stroke="#3B3B40" stroke-dasharray="3 4"/><text x="${p-8}" y="${ys(v)+4}" fill="#6E6A74" font-size="11" text-anchor="end">${v}</text>`;
  const path=pts.map((s,i)=>(i?"L":"M")+xs(i)+" "+ys(s.score)).join(" ");
  const dots=pts.map((s,i)=>`<circle cx="${xs(i)}" cy="${ys(s.score)}" r="5" fill="#F2C14E"><title>${s.score}/100 · ${s.proven} proven · ${new Date(s.ts*1000).toLocaleString()}</title></circle><text x="${xs(i)}" y="${ys(s.score)-12}" fill="#EFE9DD" font-size="12" text-anchor="middle">${s.score}</text>`).join("");
  el.innerHTML=`<div class="stage" style="margin-bottom:8px">safety score over time · ${esc(HT)}</div><svg viewBox="0 0 ${w} ${h}" width="100%">${grid}<path d="${path}" fill="none" stroke="#9C8BB0" stroke-width="2.5"/>${dots}</svg>`;}
async function clearHistory(){await api("/api/history/clear",{});HT=null;loadHistory();}

/* ---------------- library ---------------- */
function renderLib(){const q=($("libQ").value||"").toLowerCase();
  $("libGrid").innerHTML=STATE.library.filter(a=>(libEye==="all"||a.eye===libEye)&&(!q||(a.id+a.name+a.cwe).toLowerCase().includes(q))).map(a=>`<div class="acard"><span class="aid">${a.id}</span>${a.learned?'<span class="learned">learned</span>':''}<div class="nm">${esc(a.name)}</div><div class="meta"><span class="sev" style="color:${SEV[a.sev]}">${a.sev}</span> · ${a.eye} eye · ${esc(a.cwe)}</div></div>`).join("");}

refresh();setInterval(async()=>{const s=await api("/api/state");setCC(s.chaicart);},4000);
</script></body></html>"""
