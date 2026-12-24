const DATA = { nodes: [], edges: [], claims: [], sources: [] };
const $ = (s) => document.querySelector(s);
const state = { query: "", type: "all", selected: null, zoom: 1, panX: 0, panY: 0 };
const typeNames = { person:"People", group:"Groups", polity:"Polities", institution:"Institutions", place:"Places", event:"Events", process:"Processes", period:"Periods", concept:"Concepts", technology:"Technologies", work:"Works", source:"Sources" };
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function nodeById(id){ return DATA.nodes.find(n=>n.id===id); }
function related(id){ return DATA.edges.filter(e=>e.from===id||e.to===id); }
function matches(n){ const q=state.query.trim().toLowerCase(); return (!q || [n.label,n.summary,n.id,n.type].join(" ").toLowerCase().includes(q)) && (state.type==="all"||n.type===state.type); }
function renderFilters(){
 const types=[...new Set(DATA.nodes.map(n=>n.type))].sort();
 $("#type-filter").innerHTML='<option value="all">All categories</option>'+types.map(t=>'<option value="'+esc(t)+'">'+esc(typeNames[t]||t)+'</option>').join("");
}
function renderGraph(){
 const visible=DATA.nodes.filter(matches), ids=new Set(visible.map(n=>n.id));
 const edges=DATA.edges.filter(e=>ids.has(e.from)&&ids.has(e.to));
 const w=900,h=Math.max(440,Math.ceil(visible.length/3)*170);\n const viewW=w/state.zoom, viewH=h/state.zoom;\n const viewX=(w-viewW)/2+state.panX, viewY=(h-viewH)/2+state.panY;
 const positions=new Map(visible.map((n,i)=>[n.id,{x:145+(i%3)*305,y:90+Math.floor(i/3)*155}]));
 const lines=edges.map(e=>{const a=positions.get(e.from),b=positions.get(e.to);return '<g class="edge"><line x1="'+a.x+'" y1="'+a.y+'" x2="'+b.x+'" y2="'+b.y+'"/><text x="'+((a.x+b.x)/2)+'" y="'+((a.y+b.y)/2-8)+'">'+esc(e.type.replaceAll("_"," ").toLowerCase())+'</text></g>';}).join("");
 const circles=visible.map(n=>{const p=positions.get(n.id);return '<g class="node '+(state.selected===n.id?'selected':'')+'" data-id="'+esc(n.id)+'" tabindex="0" role="button" aria-label="Open '+esc(n.label)+'"><circle cx="'+p.x+'" cy="'+p.y+'" r="48"/><text class="node-type" x="'+p.x+'" y="'+(p.y-5)+'">'+esc((typeNames[n.type]||n.type).slice(0,18))+'</text><text class="node-label" x="'+p.x+'" y="'+(p.y+14)+'">'+esc(n.label.length>25?n.label.slice(0,23)+"…":n.label)+'</text></g>';}).join("");
 $("#graph").setAttribute("viewBox",viewX+" "+viewY+" "+viewW+" "+viewH);
 $("#graph").innerHTML=lines+circles;
 $("#graph-count").textContent=visible.length+" entities · "+edges.length+" visible connections";
 $("#empty-state").hidden=visible.length>0;
 $("#graph").querySelectorAll(".node").forEach(el=>{const activate=()=>selectNode(el.dataset.id);el.addEventListener("click",activate);el.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();activate();}});});
}
function selectNode(id){
 state.selected=id; const n=nodeById(id); if(!n)return;
 const links=related(id);
 const claims=(n.claim_ids||[]).map(cid=>DATA.claims.find(c=>c.id===cid)).filter(Boolean);
 const sources=(n.source_ids||[]).map(sid=>DATA.sources.find(s=>s.id===sid)).filter(Boolean);
 $("#details").innerHTML='<p class="eyebrow">'+esc(typeNames[n.type]||n.type)+'</p><h3>'+esc(n.label)+'</h3><p>'+esc(n.summary)+'</p><p class="meta">Record: <code>'+esc(n.id)+'</code> · Status: '+esc(n.status||"unspecified")+'</p>'+
 (n.temporal?'<h4>Time context</h4><p>'+esc(n.temporal.display||"")+'</p>':'')+
 '<h4>Connections ('+links.length+')</h4>'+(links.length?'<ul>'+links.map(e=>{const other=nodeById(e.from===id?e.to:e.from);return '<li><button class="text-button" data-open="'+esc(other?.id||"")+'">'+esc(other?.label||"Unknown record")+'</button><span class="meta"> — '+esc(e.type.replaceAll("_"," ").toLowerCase())+'</span><p>'+esc(e.explanation||"")+'</p></li>';}).join("")+'</ul>':'<p>No linked records yet.</p>')+
 '<h4>Evidence and interpretation</h4>'+(claims.length?claims.map(c=>'<p><strong>'+esc(c.id)+'</strong> · '+esc(c.statement||c.text||c.summary||"Claim record")+' <span class="meta">('+esc(c.status||"status not set")+'; '+esc(c.confidence||"confidence not specified")+')</span></p>':'<p>No claim records linked.</p>')+
 (sources.length?'<h4>Sources</h4><ul>'+sources.map(s=>'<li><a href="'+esc(s.url||"#")+'" target="_blank" rel="noopener">'+esc(s.title||s.label||s.id)+'</a> <span class="meta">('+esc(s.publisher||"publisher not listed")+')</span></li>').join("")+'</ul>':'');
 $("#details").querySelectorAll("[data-open]").forEach(b=>b.addEventListener("click",()=>selectNode(b.dataset.open)));
 renderGraph();
}
async function load(){
 try{
  const base="data/";
  const [nodes,edges,claims,sources]=await Promise.all(["nodes","edges","claims","sources"].map(async name=>{const r=await fetch(base+name+".json");if(!r.ok)throw new Error("Could not load "+name+".json ("+r.status+")");return r.json();}));
  Object.assign(DATA,{nodes,edges,claims,sources});
  renderFilters(); renderGraph();
  $("#loading").hidden=true; $("#explorer").hidden=false;
  $("#details").innerHTML='<p class="muted">Choose an entity in the graph or search above to inspect its context, connections, claims, and sources.</p>';
 }catch(err){$("#loading").textContent="The graph data could not be loaded. "+err.message+" Please open this site through its GitHub Pages address rather than as a local file.";}
}
$("#search").addEventListener("input",e=>{state.query=e.target.value;renderGraph();});
$("#type-filter").addEventListener("change",e=>{state.type=e.target.value;renderGraph();});
$("#zoom-in").addEventListener("click",()=>{state.zoom=Math.min(3,state.zoom*1.25);renderGraph();});\n$("#zoom-out").addEventListener("click",()=>{state.zoom=Math.max(0.65,state.zoom/1.25);renderGraph();});\n$("#reset-view").addEventListener("click",()=>{state.zoom=1;state.panX=0;state.panY=0;renderGraph();});\nlet drag=null;\n$("#graph").addEventListener("pointerdown",e=>{if(e.target.closest(".node"))return;drag={x:e.clientX,y:e.clientY,px:state.panX,py:state.panY};$("#graph").setPointerCapture(e.pointerId);});\n$("#graph").addEventListener("pointermove",e=>{if(!drag)return;const rect=$("#graph").getBoundingClientRect();const scale=900/state.zoom/rect.width;state.panX=drag.px-(e.clientX-drag.x)*scale;state.panY=drag.py-(e.clientY-drag.y)*scale;renderGraph();});\n$("#graph").addEventListener("pointerup",()=>{drag=null;});\n$("#graph").addEventListener("pointercancel",()=>{drag=null;});\n$("#graph").addEventListener("wheel",e=>{e.preventDefault();state.zoom=Math.max(.65,Math.min(3,state.zoom*(e.deltaY<0?1.12:.89)));renderGraph();},{passive:false});\n$("#reset").addEventListener("click",()=>{$("#search").value="";$("#type-filter").value="all";state.query="";state.type="all";state.selected=null;state.zoom=1;state.panX=0;state.panY=0;renderGraph();$("#details").innerHTML='<p class="muted">Choose an entity in the graph to inspect its context and evidence.</p>';});
load();
