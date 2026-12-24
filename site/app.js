const DATA = { nodes: [], edges: [], claims: [], sources: [], researchGaps: [] };
const $ = (s) => document.querySelector(s);
const state = { query: "", type: "all", selected: null, zoom: 1, panX: 0, panY: 0 };
const typeNames = { person:"People", group:"Groups", polity:"Polities", institution:"Institutions", place:"Places", event:"Events", process:"Processes", period:"Periods", concept:"Concepts", technology:"Technologies", work:"Works", source:"Sources" };
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function nodeById(id){ return DATA.nodes.find(n=>n.id===id); }
function related(id){ return DATA.edges.filter(e=>e.from===id||e.to===id); }
function matches(n){ const q=state.query.trim().toLowerCase(); return (!q || [n.label,n.summary,n.id,n.type].join(" ").toLowerCase().includes(q)) && (state.type==="all"||n.type===state.type); }

function historicalYear(value){ if(value===null||value===undefined||value==="")return null; const n=Number(value); return Number.isFinite(n)?n:null; }
function yearLabel(year){ if(year===null)return "Date not specified"; return year<0?Math.abs(year)+" BCE":year===0?"c. 1 BCE/CE boundary":year+" CE"; }
function renderTimeline(){
 const records=DATA.nodes.map(n=>({node:n,start:historicalYear(n.temporal?.start),end:historicalYear(n.temporal?.end)})).filter(x=>x.start!==null||x.end!==null).sort((a,b)=>(a.start??a.end)-(b.start??b.end));
 const host=$("#timeline-list");
 if(!records.length){host.innerHTML='<p class="muted">No dated records yet. Add temporal.start or temporal.end values with a precision note.</p>';return;}
 const years=records.flatMap(x=>[x.start,x.end].filter(v=>v!==null)); const min=Math.min(...years),max=Math.max(...years),span=Math.max(1,max-min);
 host.innerHTML=records.map(x=>{const left=(( (x.start??x.end)-min)/span)*100;const width=x.start!==null&&x.end!==null?Math.max(2,((x.end-x.start)/span)*100):2;const t=x.node.temporal||{};return '<article class="timeline-item"><div class="timeline-copy"><button class="text-button" data-timeline="'+esc(x.node.id)+'">'+esc(x.node.label)+'</button><p class="meta">'+esc(yearLabel(x.start))+' – '+esc(yearLabel(x.end))+' · '+esc(t.precision||"precision unspecified")+'</p><p>'+esc(t.certainty_note||"")+'</p></div><div class="timeline-track" aria-label="'+esc(x.node.label)+' chronology"><span style="left:'+left+'%;width:'+width+'%"></span></div></article>';}).join("");
 host.querySelectorAll("[data-timeline]").forEach(b=>b.addEventListener("click",()=>{selectNode(b.dataset.timeline);$("#explorer").scrollIntoView({behavior:"smooth",block:"start"});}));
}
function renderMap(){
 const places=DATA.nodes.filter(n=>n.type==="place"&&n.location&&Number.isFinite(n.location.lat)&&Number.isFinite(n.location.lon));
 const host=$("#map-points");
 if(!places.length){host.innerHTML='<p class="muted">No georeferenced place records yet. Add qualified location metadata to place records.</p>';return;}
 const W=900,H=420,pad=55;
 const x=lon=>pad+(lon+180)/360*(W-2*pad),y=lat=>H-pad-(lat+60)/150*(H-2*pad);
 const grid=[-120,-60,0,60,120].map(lon=>'<line class="map-grid" x1="'+x(lon)+'" y1="'+pad+'" x2="'+x(lon)+'" y2="'+(H-pad)+'"/>').join("")+
 [-30,0,30,60].map(lat=>'<line class="map-grid" x1="'+pad+'" y1="'+y(lat)+'" x2="'+(W-pad)+'" y2="'+y(lat)+'"/>').join("");
 const dots=places.map(n=>{const p=n.location;return '<g class="map-marker" tabindex="0" role="button" data-map="'+esc(n.id)+'" aria-label="Inspect '+esc(n.label)+'"><circle cx="'+x(p.lon)+'" cy="'+y(p.lat)+'" r="9"/><text x="'+(x(p.lon)+12)+'" y="'+(y(p.lat)-10)+'">'+esc(n.label)+'</text></g>';}).join("");
 host.innerHTML='<svg class="map-svg" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Schematic world coordinate plot of georeferenced historical places">'+grid+'<rect x="'+pad+'" y="'+pad+'" width="'+(W-2*pad)+'" height="'+(H-2*pad)+'" class="map-boundary"/>'+dots+'</svg><ul class="map-legend">'+places.map(n=>'<li><button class="text-button" data-map-list="'+esc(n.id)+'">'+esc(n.label)+'</button> <span class="meta">('+esc(n.region||"region unspecified")+'; '+esc(n.location.precision||"precision unspecified")+')</span><p class="meta">'+esc(n.location.note||"")+'</p></li>').join("")+'</ul><p class="meta">Schematic longitude/latitude plot, not a reconstructed historical boundary map. Markers are approximate or regional centroids where stated; modern coordinates do not imply fixed historical borders.</p>';
 host.querySelectorAll("[data-map],[data-map-list]").forEach(el=>{const open=()=>{selectNode(el.dataset.map||el.dataset.mapList);$("#explorer").scrollIntoView({behavior:"smooth",block:"start"});};el.addEventListener("click",open);el.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();open();}});});
}
function renderCoverage(){
 const counts=(key)=>DATA.nodes.reduce((a,n)=>{const v=key(n)||"Not recorded";a[v]=(a[v]||0)+1;return a;},{});
 const byType=counts(n=>n.type),byRegion=counts(n=>n.region);
 const dated=DATA.nodes.filter(n=>n.temporal&&(n.temporal.start!==undefined||n.temporal.end!==undefined)).length;
 const linked=DATA.nodes.filter(n=>(n.source_ids||[]).length>0).length;
 const sourcedClaims=DATA.claims.filter(c=>(c.source_ids||[]).length>0).length;
 const totalClaims=DATA.claims.length;\n const gapCounts=DATA.researchGaps.reduce((a,g)=>{a[g.status]=(a[g.status]||0)+1;return a;},{});\n const gapCards=DATA.researchGaps.map(g=>`<article class="gap-card"><div><strong>${esc(g.scope)}</strong><span class="meta">${esc(g.priority)} priority · ${esc(g.status)}</span></div><p>${esc(g.rationale)}</p><p class="meta">Regions: ${esc(g.regions.join(", "))}</p><p class="meta">Research questions: ${g.questions.length}</p></article>`).join("");
 const bar=(title,obj)=>'<section class="coverage-group"><h4>'+title+'</h4>'+Object.entries(obj).sort((a,b)=>b[1]-a[1]).map(([k,v])=>'<div class="coverage-row"><span>'+esc(k)+'</span><span class="coverage-bar"><i style="width:'+Math.max(3,v/DATA.nodes.length*100)+'%"></i></span><strong>'+v+'</strong></div>').join("")+'</section>';
 const missing=DATA.nodes.filter(n=>!n.region||!n.temporal?.precision||!(n.source_ids||[]).length).map(n=>n.label);
 $("#coverage-dashboard").innerHTML='<div class="coverage-stats"><article><strong>'+DATA.nodes.length+'</strong><span>entities</span></article><article><strong>'+DATA.edges.length+'</strong><span>relationships</span></article><article><strong>'+dated+'/'+DATA.nodes.length+'</strong><span>with date bounds</span></article><article><strong>'+linked+'/'+DATA.nodes.length+'</strong><span>with source links</span></article><article><strong>'+sourcedClaims+'/'+totalClaims+'</strong><span>claims with sources</span></article></div><div class="coverage-columns">'+bar("Entity types",byType)+bar("Recorded regions",byRegion)+'</div><section class="coverage-group"><h4>Metadata review queue</h4><p class="meta">Records missing region, temporal precision, or direct source links should be reviewed. Missing metadata is a research prompt, not proof of historical absence.</p>'+(missing.length?'<ul>'+missing.map(x=>'<li>'+esc(x)+'</li>').join("")+'</ul>':'<p>No missing items detected by these basic checks.</p>')+'</section><section class="coverage-group"><h4>Open research agenda (${DATA.researchGaps.length} registered gaps)</h4><div class="gap-grid">${gapCards}</div><p class="meta">Status counts: ${Object.entries(gapCounts).map(([k,v])=>esc(k)+" "+v).join(" · ")}</p><p><a href="docs/GLOBAL_COVERAGE_AND_RESEARCH.md">Read the global research process</a> · <a href="data/research_gaps.json">Open the research register</a></p></section><p class="meta">This dashboard measures the current dataset only. It does not measure historical importance, population, cultural value, or the completeness of a region’s history.</p>';
}

function renderFilters(){
 const types=[...new Set(DATA.nodes.map(n=>n.type))].sort();
 $("#type-filter").innerHTML='<option value="all">All categories</option>'+types.map(t=>'<option value="'+esc(t)+'">'+esc(typeNames[t]||t)+'</option>').join("");
}
function renderGraph(){
 const visible=DATA.nodes.filter(matches), ids=new Set(visible.map(n=>n.id));
 const edges=DATA.edges.filter(e=>ids.has(e.from)&&ids.has(e.to));
 const w=900,h=Math.max(440,Math.ceil(visible.length/3)*170);
 const viewW=w/state.zoom, viewH=h/state.zoom;
 const viewX=(w-viewW)/2+state.panX, viewY=(h-viewH)/2+state.panY;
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
 '<h4>Evidence and interpretation</h4>'+(claims.length?claims.map(c=>'<p><strong>'+esc(c.id)+'</strong> · '+esc(c.statement||c.text||c.summary||"Claim record")+' <span class="meta">('+esc(c.status||"status not set")+'; '+esc(c.confidence||"confidence not specified")+')</span></p>').join(""):'<p>No claim records linked.</p>')+
 (sources.length?'<h4>Sources</h4><ul>'+sources.map(s=>'<li><a href="'+esc(s.url||"#")+'" target="_blank" rel="noopener">'+esc(s.title||s.label||s.id)+'</a> <span class="meta">('+esc(s.publisher||"publisher not listed")+')</span></li>').join("")+'</ul>':'');
 $("#details").querySelectorAll("[data-open]").forEach(b=>b.addEventListener("click",()=>selectNode(b.dataset.open)));
 renderGraph();
}
async function load(){
 try{
  const base="data/";
  const [nodes,edges,claims,sources]=await Promise.all(["nodes","edges","claims","sources","research_gaps"].map(async name=>{const r=await fetch(base+name+".json");if(!r.ok)throw new Error("Could not load "+name+".json ("+r.status+")");return r.json();}));
  Object.assign(DATA,{nodes,edges,claims,sources,researchGaps:research_gaps});
  renderFilters(); renderGraph(); renderTimeline(); renderMap(); renderCoverage();
  $("#loading").hidden=true; $("#explorer").hidden=false;
  $("#details").innerHTML='<p class="muted">Choose an entity in the graph or search above to inspect its context, connections, claims, and sources.</p>';
 }catch(err){$("#loading").textContent="The graph data could not be loaded. "+err.message+" Please open this site through its GitHub Pages address rather than as a local file.";}
}
$("#search").addEventListener("input",e=>{state.query=e.target.value;renderGraph();});
$("#type-filter").addEventListener("change",e=>{state.type=e.target.value;renderGraph();});
$("#zoom-in").addEventListener("click",()=>{state.zoom=Math.min(3,state.zoom*1.25);renderGraph();});
$("#zoom-out").addEventListener("click",()=>{state.zoom=Math.max(0.65,state.zoom/1.25);renderGraph();});
$("#reset-view").addEventListener("click",()=>{state.zoom=1;state.panX=0;state.panY=0;renderGraph();});
let drag=null;
$("#graph").addEventListener("pointerdown",e=>{if(e.target.closest(".node"))return;drag={x:e.clientX,y:e.clientY,px:state.panX,py:state.panY};$("#graph").setPointerCapture(e.pointerId);});
$("#graph").addEventListener("pointermove",e=>{if(!drag)return;const rect=$("#graph").getBoundingClientRect();const scale=900/state.zoom/rect.width;state.panX=drag.px-(e.clientX-drag.x)*scale;state.panY=drag.py-(e.clientY-drag.y)*scale;renderGraph();});
$("#graph").addEventListener("pointerup",()=>{drag=null;});
$("#graph").addEventListener("pointercancel",()=>{drag=null;});
$("#graph").addEventListener("wheel",e=>{e.preventDefault();state.zoom=Math.max(.65,Math.min(3,state.zoom*(e.deltaY<0?1.12:.89)));renderGraph();},{passive:false});
$("#reset").addEventListener("click",()=>{$("#search").value="";$("#type-filter").value="all";state.query="";state.type="all";state.selected=null;state.zoom=1;state.panX=0;state.panY=0;renderGraph();$("#details").innerHTML='<p class="muted">Choose an entity in the graph to inspect its context and evidence.</p>';});
load();
