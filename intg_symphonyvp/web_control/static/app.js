(() => {
  const $ = id => document.getElementById(id);
  let lastStreamActivityAt = 0, lastCurve = null, lastDisplayPeak = null, activeStyle = 'symphony';
  const fmt = (v, digits=1) => Number.isFinite(Number(v)) ? Number(v).toFixed(digits).replace(/\.0$/,'') : '—';
  const clamp = (v,a,b) => Math.max(a,Math.min(b,v));
  function find(obj, keys, seen = new Set()) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj) || seen.has(obj)) return undefined;
    seen.add(obj);
    for (const k of keys) if (Object.prototype.hasOwnProperty.call(obj,k) && obj[k] != null && typeof obj[k] !== 'object') return obj[k];
    for (const value of Object.values(obj)) if (value && typeof value === 'object' && !Array.isArray(value)) { const r=find(value,keys,seen); if(r!==undefined)return r; }
    return undefined;
  }
  function arrays(obj, seen = new Set()) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj) || seen.has(obj)) return null;
    seen.add(obj); const x=obj.lut_in_nits,y=obj.lut_out;
    if(Array.isArray(x)&&Array.isArray(y)&&x.length>1&&y.length===x.length)return{x,y};
    for(const value of Object.values(obj))if(value&&typeof value==='object'&&!Array.isArray(value)){const r=arrays(value,seen);if(r)return r;}
    return null;
  }
  function setMetric(id,value,digits=1,suffix=''){ $(id).textContent=value===undefined?'—':fmt(value,digits)+suffix; }
  const M1=2610/16384,M2=(2523/4096)*128,C1=3424/4096,C2=(2413/4096)*32,C3=(2392/4096)*32;
  function pq(nits){const l=clamp(Number(nits)/10000,0,1),p=Math.pow(l,M1);return Math.pow((C1+C2*p)/(1+C3*p),M2);}
  function smoothPath(points){
    if(points.length<2)return'';let d=`M${points[0][0].toFixed(1)} ${points[0][1].toFixed(1)}`;
    for(let i=1;i<points.length;i++){const prev=points[i-1],cur=points[i],mx=(prev[0]+cur[0])/2,my=(prev[1]+cur[1])/2;d+=` Q${prev[0].toFixed(1)} ${prev[1].toFixed(1)} ${mx.toFixed(1)} ${my.toFixed(1)}`;}
    const p=points[points.length-1];return d+` T${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
  }
  const peakOf=v=>Number(v)>0?Number(v):100;
  const tx=n=>66+pq(n)*814;
  const ty=(n,peak)=>260-clamp((pq(n)-pq(0))/(pq(peak)-pq(0)),0,1)*240;
  let markers={};
  function drawMarkers(points,peak){
    const vline=(v,cls,label,y)=>{if(!(Number(v)>0))return'';const x=tx(v),end=x>760;
      return `<path class="${cls}" d="M${x.toFixed(1)} 20V260"/><text class="${cls}" x="${(x+(end?-8:8)).toFixed(1)}" y="${y}" text-anchor="${end?'end':'start'}">${label} ${Math.round(v*10)/10}</text>`;};
    let html=vline(markers.brightest,'brightest','brightest',40)+vline(markers.mapped,'mapped','mapped for',248);
    for(let i=0;i<points.x.length;i++){const n=Number(points.x[i]),out=clamp(Number(points.y[i]),0,1)*peak;
      if(n>=.5&&Math.abs(out-n)>n*.05){const x=tx(n),y=ty(out,peak);html+=`<circle class="knee" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="6"/><text class="knee" x="${(x+14).toFixed(1)}" y="${(y-10).toFixed(1)}">leaves 1:1 at ${fmt(n,2)}</text>`;break;}}
    $('markers').innerHTML=html;
  }
  function setAxes(style, displayPeak){
    const grid=$('gridLines'),labels=$('axisLabels');let paths=[],texts=[];
    if(style==='symphony'){
      const yt=[['100%',20],['75%',80],['50%',140],['25%',200],['0',260]];
      for(const [t,y] of yt){paths.push(`M66 ${y}H880`);texts.push(`<text x="58" y="${y+4}" text-anchor="end">${t}</text>`);}
      const xt=[['0.1',pq(.1)],['1',pq(1)],['10',pq(10)],['100',pq(100)],['1k',pq(1000)],['10k',pq(10000)]];
      for(const [t,v] of xt){const x=66+v*814;paths.push(`M${x.toFixed(1)} 20V260`);texts.push(`<text x="${x.toFixed(1)}" y="286" text-anchor="middle">${t}</text>`);}
      $('xAxisTitle').textContent='INPUT · PQ / NITS';$('yAxisTitle').textContent='OUTPUT · SHARE OF DISPLAY WHITE';$('referenceCurve').style.display='none';$('curveEnd').style.display='none';
    }else{
      const peak=peakOf(displayPeak);
      for(const v of [...[.1,1,10,100,1000].filter(v=>v<peak/1.5),peak]){const y=ty(v,peak);paths.push(`M66 ${y.toFixed(1)}H880`);texts.push(`<text x="58" y="${(y+4).toFixed(1)}" text-anchor="end">${fmt(v)}</text>`);}
      for(const [t,v] of [['0.1',.1],['1',1],['10',10],['100',100],['1k',1000],['10k',10000]]){const x=tx(v);paths.push(`M${x.toFixed(1)} 20V260`);texts.push(`<text x="${x.toFixed(1)}" y="286" text-anchor="middle">${t}</text>`);}
      $('referenceCurve').style.display='block';$('curveEnd').style.display='none';
      $('referenceCurve').setAttribute('d',`M66 260L${tx(peak).toFixed(1)} 20H880`);
    }
    grid.innerHTML=paths.join(' ');labels.innerHTML=texts.join(' ');
  }
  function drawCurve(points, displayPeak = lastDisplayPeak){
    const coords=[];
    for(let i=0;i<points.x.length;i++){
      const x=Number(points.x[i]),y=Number(points.y[i]);if(!Number.isFinite(x)||!Number.isFinite(y))continue;
      let px,py;
      if(activeStyle==='symphony'){px=66+pq(x)*814;py=260-clamp(y,0,1)*240;}
      else{const peak=peakOf(displayPeak);px=tx(x);py=ty(clamp(y,0,1)*peak,peak);}
      coords.push([px,py]);
    }
    if(coords.length>1){
      const tess=activeStyle==='tesseract';
      const line=tess?'M'+coords.map(c=>c[0].toFixed(1)+' '+c[1].toFixed(1)).join(' L'):smoothPath(coords);
      $('toneCurve').setAttribute('d',line);
      $('curveFill').setAttribute('d',tess?`${line} L${coords[coords.length-1][0].toFixed(1)} 260 L${coords[0][0].toFixed(1)} 260Z`:'');
      if(tess)drawMarkers(points,peakOf(displayPeak));else $('markers').innerHTML='';
      const end=coords[coords.length-1];$('curveEnd').setAttribute('cx',end[0]);$('curveEnd').setAttribute('cy',end[1]);$('curveEnd').style.display='block';lastCurve=points;$('curveState').textContent='LIVE LUT · '+points.x.length+' POINTS';
    }
  }
  function clearCurve(state='IDLE · AWAITING LUT'){
    lastCurve=null;
    $('toneCurve').setAttribute('d','');
    $('curveFill').setAttribute('d','');
    $('curveEnd').style.display='none';
    $('markers').innerHTML='';
    $('curveState').textContent=state;
  }
  function renderCurve(){$('curvePanel').classList.toggle('tess',activeStyle==='tesseract');$('markers').innerHTML='';$('curveFill').setAttribute('d','');setAxes(activeStyle,lastDisplayPeak);if(lastCurve)drawCurve(lastCurve,lastDisplayPeak);$('symphonyTab').classList.toggle('active',activeStyle==='symphony');$('tesseractTab').classList.toggle('active',activeStyle==='tesseract');}
  function handle(data){
    let d;try{d=JSON.parse(data)}catch{return;}lastStreamActivityAt=Date.now();
    const input=find(d,['present']),version=find(d,['version']);if(version!==undefined)$('version').textContent='· v'+version;
    const engine=find(d,['engine_running']);const telemetryPresent=find(d,['frame_peak_nits','frame_avg_nits','smoothed_peak_nits'])!==undefined;const hasInput=input===true||(input!==false&&telemetryPresent);
    $('inputState').textContent=hasInput?'SOURCE ACTIVE':'NO INPUT / IDLE';
    const display=find(d,['display_peak','display_peak_nits']);lastDisplayPeak=Number.isFinite(Number(display))?Number(display):lastDisplayPeak;
    setMetric('framePeak',find(d,['frame_peak_nits']),1);setMetric('smoothedPeak',find(d,['smoothed_peak_nits']),1);setMetric('brightness',find(d,['frame_avg_nits']),2);
    const frame=find(d,['frame']),fps=find(d,['fps']);if(frame!==undefined||fps!==undefined)$('frameInfo').textContent=`Frame ${frame??'—'} · ${fmt(fps,1)} FPS`;
    const src=find(d,['curve_source']);if(src!==undefined)$('curveSource').textContent=String(src).toUpperCase();
    const sourcePeak=find(d,['source_peak_nits','input_peak_nits','frame_peak_nits']);$('curveContext').textContent=`Input peak ${fmt(sourcePeak,0)} nits · Output target ${fmt(display,0)} nits`;
    markers={brightest:find(d,['frame_peak_nits']),mapped:find(d,['source_peak_nits'])};
    const pts=arrays(d);if(pts){lastCurve=pts;drawCurve(pts,lastDisplayPeak);}
    $('dot').className='dot live';$('connectionText').textContent='CONNECTED';$('updated').textContent='Updated '+new Date().toLocaleTimeString();
    if(engine===false||!hasInput)clearCurve();
  }
  $('symphonyTab').addEventListener('click',()=>{activeStyle='symphony';renderCurve();});
  $('tesseractTab').addEventListener('click',()=>{activeStyle='tesseract';renderCurve();});
  renderCurve();
  const base=window.location.pathname.replace(/\/?$/, '/');
  const es=new EventSource(base+'api/live');es.onmessage=e=>handle(e.data);
  es.addEventListener('bridge',e=>{lastStreamActivityAt=Date.now();let s={};try{s=JSON.parse(e.data)}catch{}if(s.state==='connected'){$('dot').className='dot live';$('connectionText').textContent='CONNECTED';}else if(s.state){$('dot').className='dot error';$('connectionText').textContent=s.state.toUpperCase();}});
  es.addEventListener('heartbeat',()=>{lastStreamActivityAt=Date.now();});
  es.onerror=()=>{$('dot').className='dot error';$('connectionText').textContent='RECONNECTING';};
  setInterval(()=>{if(lastStreamActivityAt&&Date.now()-lastStreamActivityAt>5000){$('dot').className='dot error';$('connectionText').textContent='STALE DATA';}},2000);
})();
