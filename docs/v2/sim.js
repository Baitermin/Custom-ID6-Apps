// Standalone design study. No IPC, vehicle APIs, network requests or real commands.
const $ = selector => document.querySelector(selector);
const pages = ["Studio","Boost","Shift","Thermal","Performance","Diagnostics","Service","Recorder","Tuning","Lights","Grip"];
const root = $("main");
const args = new URLSearchParams(location.search);
const still = args.has("still") || matchMedia("(prefers-reduced-motion: reduce)").matches;
let page = Math.max(0, pages.indexOf(location.hash.slice(1))), tick = 0, peak = 0, start = 0;
const signals = [["Boost",1.42,"bar"],["Oil temp",92,"°C"],["Coolant",98,"°C"],["Intake air",34,"°C"],["Gearbox",67,"°C"],["Voltage",14.1,"V"],["Lambda",1.01,"λ"],["Rail pressure",180,"bar"],["Timing",12.5,"°"]];
const slots = [0,1,2,3,4,5];
let selected = -1;
function scale(){root.style.setProperty("--zoom",Math.min(innerWidth/1280,innerHeight/480))}
window.onresize = scale;
scale();
function theme(hex){
  if (!/^#[a-f0-9]{6}$/i.test(hex)) return;
  id6Accent(hex,root);
  $("#tone").textContent=Object.keys(id6Palette).find(n=>id6Palette[n]===hex)||hex;
  try {localStorage.setItem("id6.sim.accent",hex)} catch {}
  document.querySelectorAll("[data-hex]").forEach(b=>b.classList.toggle("active",b.dataset.hex===hex));
}
let saved;
try {saved=localStorage.getItem("id6.sim.accent")} catch {}
theme(args.get("colour")||saved||id6Palette.Bronze);
id6Logo($("#logo"),"../../source/web/branding/wordmark.png");
const card=(w,h,body,cls="")=>`<article class="${cls}" style="grid-column:span ${w};grid-row:span ${h}">${body}</article>`;
const title=(label,detail="")=>`<h3>${label}<em>${detail}</em></h3>`;
const value=(n,unit="",cls="")=>`<div class="value ${cls}">${n}<small>${unit}</small></div>`;
const line=(name,detail="",num="")=>`<div class="line"><small>${num}</small><b>${name}</b><em>${detail}</em></div>`;
const btn=(label,cls="")=>`<button class="${cls}" data-demo>${label}</button>`;
const progress=n=>`<div class="progress"><div style="width:${n}%"></div></div>`;
const graph=i=>`<div class="chart"><svg class="plot" viewBox="0 0 300 92" preserveAspectRatio="none" data-graph="${i}"><defs><linearGradient id="p${i}" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".36"/><stop offset="1" stop-color="currentColor" stop-opacity=".01"/></linearGradient></defs><path fill="url(#p${i})"/><path fill="none" stroke="currentColor" stroke-width="2" vector-effect="non-scaling-stroke"/></svg></div>`;
const segment=(rpm,count=56)=>`<div class="bar">${Array.from({length:count},(_,i)=>`<i style="background:${i>=rpm/8000*count?"":i/count>.86?"#fa464d":i/count>.75?"#ffbf35":"var(--accent)"}"></i>`).join("")}</div>`;
function studio(){
  return card(7,6,title("Accent colour","Preview")+`<div class="swatches">${Object.entries(id6Palette).map(([name,c])=>`<button data-hex="${c}"><i class="dot" style="background:${c}"></i>${name}</button>`).join("")}</div><div class="row">Custom RGB <input type="color" aria-label="Custom colour" value="${root.style.getPropertyValue("--accent")}"><small>Preview only</small></div>`,"hero")+
  card(5,6,title("Personalisation")+line("Screen effects","Snow · Rain · Meteor")+line("Car image","F20")+line("Restore factory","Review")+line("Restart iDrive","Review")+'<small>Native colour changes require an iDrive restart. This preview affects this page only.</small>');
}
function boost(){
  return slots.map((s,i)=>{
    const [label,n,u]=signals[s];
    return card(4, i<3?3:2, title(label,`<button style="padding:0 6px;font-size:14px" data-slot="${i}" aria-label="Cycle ${label}">↻</button>`)+value(`<span data-reading="${s}">${n}</span>`,u)+graph(s),i<3?"hero":"compact")
  }).join("") + card(12,1,'<div class="row"><b>4,620 RPM</b><div class="grow">'+segment(4620)+'</div><small>8,000</small></div>',"compact");
}
function shift(){
  return card(12,2,title("Engine speed","× 1,000 rpm")+segment(6440)+'<div class="row" style="justify-content:space-between;font-size:15px">'+[0,1,2,3,4,5,6,7,8].map(i=>'<b>'+i+'</b>').join("")+'</div>',"compact")+
    card(4,4,title("Speed")+value(118,"km/h","big")+'<small>Digital speed</small>')+
    card(4,4,title("Gear","Sport")+'<div style="text-align:center;font-weight:700;font-size:144px;line-height:1;color:var(--accent)">3</div>'+progress(94),"hero")+
    card(4,4,title("RPM","6,500 target")+value("6,440")+line("Oil","92 °C")+line("Boost","1.42 bar"),"compact");
}
function thermal(){
  return [["Engine oil",92,85],["Coolant",98,75],["Gearbox",67,40]].map(([label,n,target],i)=>card(4,6,title(label)+value(n,"°C","big")+graph(i)+line("Target",target+" °C")+progress(100)+'<small class="ok">Target reached</small>',i?"":"hero")).join("");
}
function performance(){
  return card(7,6,title("0 – 100 km/h","Personal best")+value("5.19","s","big")+segment(7999,36)+line("0 – 30 km/h","1.92 s")+line("Peak speed","102 km/h"),"hero")+
    card(5,6,title("Run history","Seconds")+line("Latest","5.19","03")+line("Previous","5.28","02")+line("First run","5.46","01")+line("Improvement","−0.09 s")+btn("Detailed results"));
}
function diagnostics(){
  return card(7,6,title("Fault memory","Demo scan")+value("02","sample entries","big")+line("Engine","1 stored")+line("Transmission","1 stored")+btn("Review entries","focus"),"hero")+
    card(5,6,title("Battery voltage")+value("14.1","V")+graph(1)+'<small>Read-only illustration. Original confirmations remain required.</small>');
}
function service(){
  return card(8,6,title("Service timeline","4 records")+[["12 Dec 25","Engine oil","84,210"],["19 Jun 24","Microfilter","69,215"],["24 Oct 23","Brake fluid","61,470"],["12 Jan 23","Vehicle check","53,992"]].map(([d,c,k])=>line(c,k+" km","●　"+d)).join(""),"hero")+
    card(4,6,title("Service history")+btn("Review entry","focus")+btn("Service status")+btn("Backup history")+btn("Restore a copy")+'<small>Entry verification required</small>');
}
function recorder(){
  return card(7,6,title("Saved reports","Local")+line("12 Dec　14:32","1.2 MB","03")+line("11 Dec　11:11","0.9 MB","02")+line("08 Dec　08:43","1.1 MB","01")+btn("Review snapshot","focus"),"hero")+
    card(5,6,title("Snapshot storage")+value("3","/ 5 slots")+progress(60)+line("Used","3.2 MB")+'<small>Up to 3 MB each. Collection requires the engine to be running.</small>');
}
function tuning(){
  return card(7,6,title("MG Flasher","Example profile")+value("Map 2","","big")+line("Sample active map","Custom Stage 2")+'<div class="row">'+btn("Map 1")+btn("Map 2","active")+btn("Map 3")+'</div><small class="warn">Compatibility unverified · No commands available</small>',"hero")+
    card(5,6,title("Configuration")+line("Burbles","Default")+line("Cooling","Default")+line("Exhaust","Automatic")+'<small>Original prerequisites and confirmations apply. No tuning actions in this demo.</small>');
}
function lights(){
  return card(8,6,title("F20 · M140i artwork","Standby")+'<img class="vehicle" alt="M140i front and rear" src="../../source/native/art/mstrobe_cars/M140i.webp"><div class="row"><b class="grow">Front　 OFF</b><b>Rear　 OFF</b></div>',"hero")+
    card(4,6,title("Light patterns")+btn("Front")+btn("Rear")+btn("Patterns")+'<b class="warn">Off-road use only</b>'+btn("STOP","stop"));
}
function grip(){
  const rings=[36,72,108,144].map(r=>`<circle r="${r}" fill="none" stroke="#424955" stroke-dasharray="${r===144?'0':'3 4'}"/>`).join("");
  return card(5,6,`<svg class="gball" viewBox="-180 -158 360 316">${rings}<path d="M-145 0H145M0 -145V145" stroke="#59616b"/><g fill="#a2aab5" font-size="13"><text x="5" y="-75">0.5</text><text x="5" y="-133">1.0</text><text x="-170" y="5">L</text><text x="158" y="5">R</text></g><path id="trail" fill="none" stroke="currentColor" stroke-width="3"/><circle id="ball" r="11" fill="currentColor" stroke="white" stroke-width="2"/></svg>`,"hero")+
    card(4,6,title("Current G-force")+value('<span id="force"></span>',"g","big")+line("Lateral",'<span id="lat"></span>')+line("Longitudinal",'<span id="long"></span>')+graph(0))+
    card(3,6,title("Session")+value('<span id="peak"></span>',"g")+'<small>Peak acceleration</small>'+line("Time",'<span id="elapsed"></span>')+'<button id="reset">Reset session</button>');
}
const screens=[studio,boost,shift,thermal,performance,diagnostics,service,recorder,tuning,lights,grip];
function force(t){return [.64*Math.sin(t*.078+1.85),.42*Math.cos(t*.112+.72)]}
function sample(t,i){
  return 18*Math.sin(t*.22+i*4)+13*Math.cos(t*.51+i)+4*Math.cos(t*2.7+i);
}
function frame(){
  if(!still)document.querySelectorAll("[data-reading]").forEach(node=>{
    const i=+node.dataset.reading;
    const n=signals[i][1];
    const precision=String(n).split(".")[1]?.length||0;
    node.textContent=(n-sample(tick,i)*[.015,.035,.04,.063,.035,.007,.002,.7,.08][i]).toFixed(precision);
  });
  document.querySelectorAll("[data-graph]").forEach(svg=>{
    const i=+svg.dataset.graph;
    const path=Array.from({length:61},(_,x)=>{
      const t=tick+x-60;
      const y=page===10?88-Math.hypot(...force(t))*92:page===3?28+42*(1-x/60)**3+4*Math.sin(t*.3+i):46+sample(t,i);
      return (x?"L":"M")+x*5+" "+y.toFixed(1);
    }).join("");
    svg.lastElementChild.setAttribute("d",path);
    svg.children[1].setAttribute("d",path+"L300 92H0Z");
  });
  if(page!==10)return;
  const [x,y]=force(tick),g=Math.hypot(x,y);
  peak=Math.max(peak,g);
  $("#ball").setAttribute("cx",144*x);$("#ball").setAttribute("cy",-144*y);
  $("#trail").setAttribute("d",Array.from({length:Math.min(28,tick-start+1)},(_,i)=>{
    const [a,b]=force(tick-i);return (i?"L":"M")+a*144+" "+(-b*144);
  }).join(""));
  $("#force").textContent=g.toFixed(2);$("#peak").textContent=peak.toFixed(2);
  $("#lat").textContent=x.toFixed(2)+" g";$("#long").textContent=y.toFixed(2)+" g";
  $("#elapsed").textContent=((tick-start)/10).toFixed(1)+" s";
}
function show(index){
  const prior=page;
  page=(index+pages.length)%pages.length;
  if(page===10&&prior!==10){start=tick;peak=0}
  try {history.replaceState(null,"","#"+pages[page])} catch {}
  $("#name").textContent=pages[page];
  $("#count").textContent=String(page+1).padStart(2,"0")+" / 11";
  $("#note").textContent=page===10?"Grip concept · Simulated G-force":"Offline sample data";
  const first=Math.min(4,Math.max(0,page-3));
  $("nav").innerHTML=pages.slice(first,first+7).map((name,i)=>`<button data-page="${i+first}" class="${i+first===page?"on":""}"><small>${String(first+i+1).padStart(2,"0")}</small>${name}</button>`).join("");
  $("section").className=page===1?"boost":"";
  $("section").innerHTML=screens[page]();
  selected=-1;theme(root.style.getPropertyValue("--accent"));frame();
}
document.onclick=e=>{
  const b=e.target.closest("button");if(!b)return;
  if(b.dataset.page!==undefined)show(+b.dataset.page);
  if(b.dataset.hex){theme(b.dataset.hex);$("input").value=b.dataset.hex;}
  if(b.dataset.slot!==undefined){
    const idx=+b.dataset.slot;
    do slots[idx]=(slots[idx]+1)%signals.length;while(slots.indexOf(slots[idx])!==idx||slots.lastIndexOf(slots[idx])!==idx);
    show(1);$(`[data-slot="${idx}"]`).focus();
  }
  if(b.id==="reset"){peak=0;start=tick;frame()}
  if(b.hasAttribute("data-demo"))$("#note").textContent="Illustration only · No action sent";
};
document.oninput=e=>{if(e.target.type==="color")theme(e.target.value)};
document.onkeydown=e=>{
  if(e.key==="ArrowLeft"||e.key==="ArrowRight")show(page+(e.key==="ArrowLeft"?-1:1));
  if(e.key==="ArrowDown"||e.key==="ArrowUp"){
    e.preventDefault();
    const controls=[...document.querySelectorAll("nav button,section button,section input")];
    selected=(controls.indexOf(document.activeElement)+(e.key==="ArrowUp"?-1:1)+controls.length)%controls.length;
    controls[selected].focus();
  }
};
show(page);
if(!still)setInterval(()=>{if(!document.hidden){tick++;frame()}},100);
