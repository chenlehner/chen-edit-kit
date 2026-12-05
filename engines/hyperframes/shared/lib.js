// Shared helpers for animated Shorts pages. Built by Chen Lehner.
// Load after assets/gsap.min.js and assets/words.js. Everything here is deterministic
// (same input, same frames), which the renderer needs.
(function(){
const W = window.WORDS; // {dur, words:[{t: text, s: start, e: end}]} written by words.py
const norm = s => s.toLowerCase().replace(/[^a-z0-9%']/g,'');
const toks = W.words.map(w=>norm(w.t));

// ---- timing: find the moment a phrase is spoken ----
// at('put a small sign') -> the second that phrase starts, minus a small lead.
// nth picks a later occurrence (0 = first). Throws if the phrase is not in the words.
window.at = function(phrase, nth=0, lead=0.1){
  const ph = phrase.split(/\s+/).map(norm);
  let hit=-1;
  for(let i=0;i<=toks.length-ph.length;i++){
    if(ph.every((p,j)=>toks[i+j]===p)){ if(nth--===0){hit=i;break;} }
  }
  if(hit<0) throw new Error('phrase not found: '+phrase);
  return Math.max(0, W.words[hit].s - lead);
};
// same, but returns null (and logs a warning) instead of stopping the page
window.atq = function(phrase, nth=0, lead=0.1){
  try{ return at(phrase,nth,lead); }catch(e){ console.warn('missing phrase: '+phrase); return null; }
};
// the second a phrase ends
window.endOf = function(phrase, nth=0){
  const ph = phrase.split(/\s+/).map(norm);
  for(let i=0;i<=toks.length-ph.length;i++){
    if(ph.every((p,j)=>toks[i+j]===p)){ if(nth--===0) return W.words[i+ph.length-1].e; }
  }
  throw new Error('phrase not found: '+phrase);
};
window.DUR = Math.floor(W.dur*30)/30;        // length of the Short, on a whole frame
window.snap = t => Math.round(t*30)/30;      // put a time on a whole frame
window.IR = {immediateRender:false};         // spread into gsap.fromTo() so a later tween does not show early

// ---- captions ----
// Split the words into short caption chunks: a chunk closes at maxWords, at maxChars, or at
// punctuation. Set window.CAPMAX to a hard character limit if a line must never be longer.
window.chunks = function(maxWords=3, maxChars=20, from=0, to=1e9){
  const out=[]; let cur=[];
  const HARD=window.CAPMAX||1e9;
  W.words.forEach(w=>{ if(w.s<from||w.s>=to) return;
    if(cur.length&&(cur.map(x=>x.t).join(' ')+' '+w.t).length>HARD){out.push(cur);cur=[];}
    cur.push(w); const txt=cur.map(x=>x.t).join(' ');
    if(cur.length>=maxWords||txt.length>=maxChars||/[.,?!:]$/.test(w.t)){out.push(cur);cur=[];}
  });
  if(cur.length) out.push(cur);
  // a lone trailing word joins the chunk before it when there is room
  const m=[]; out.forEach(c=>{ if(m.length&&c.length===1&&(m[m.length-1].map(x=>x.t).join(' ')+' '+c[0].t).length<=Math.min(maxChars+4,HARD)) m[m.length-1]=m[m.length-1].concat(c); else m.push(c);});
  return m;
};
// Build one <div class="cap"> per chunk inside el and show each while it is spoken.
// Options: words, chars (chunk size), cls (class name), key (a RegExp: matching words get
// <span class="k">), fix (a function that corrects a misheard word), upper (true for capitals),
// hold (seconds a caption stays after its last word), pop (false for no small rise),
// box (the element behind the captions, such as a dark strip: it is hidden whenever no caption
// is showing, so frame 0 never shows an empty box; it is el unless you say otherwise, and
// box:false keeps it on screen the whole time).
window.caps = function(tl, el, o={}){
  const CH=chunks(o.words||3, o.chars||18, 0, DUR); const out=[]; const shown=[];
  CH.forEach((c,i)=>{
    const d=document.createElement('div'); d.className=o.cls||'cap';
    d.innerHTML=c.map(w=>{let t=w.t; if(o.fix) t=o.fix(t); const bare=t.replace(/[^A-Za-z0-9%'-]/g,''); return o.key&&o.key.test(bare)?`<span class="k">${t}</span>`:t;}).join(' ');
    if(o.upper) d.innerHTML=d.innerHTML.toUpperCase();
    el.appendChild(d);
    const t0=snap(Math.max(0,c[0].s-1/30)); const nx=CH[i+1]?CH[i+1][0].s-1/30:DUR; const t1=snap(Math.min(nx,c[c.length-1].e+(o.hold||0.6),DUR));
    if(t1>t0){ tl.set(d,{opacity:1},t0); if(o.pop!==false) tl.fromTo(d,o.from||{y:14},{y:0,duration:.14,ease:'power2.out',immediateRender:false},t0); tl.set(d,{opacity:0},t1); shown.push([t0,t1]); }
    out.push(d);
  });
  // The box shows only while a caption does. Captions with a gap of two frames or less between
  // them count as one stretch, so the box does not blink between them.
  const box = o.box===undefined ? el : o.box;
  if(box){
    box.style.opacity='0';
    const runs=[]; shown.forEach(([a,b])=>{ const r=runs[runs.length-1]; if(r&&a-r[1]<=2/30+1e-6) r[1]=Math.max(r[1],b); else runs.push([a,b]); });
    runs.forEach(([a,b])=>{ tl.set(box,{opacity:1},a); tl.set(box,{opacity:0},b); });
  }
  return out;
};

// ---- the face window ----
// cut.py always writes the camera picture at 1080x608.
// frameCam: place the <video> inside a clipped box so the point (fx, fy) of the camera picture
// lands at (cx, cy) of the box, at scale k.
window.frameCam = function(video, boxW, boxH, fx, fy, k, cx, cy){
  cx = cx===undefined? boxW/2: cx; cy = cy===undefined? boxH/2: cy;
  video.style.position='absolute'; video.style.width=(1080*k)+'px'; video.style.height=(608*k)+'px';
  video.style.left=(cx - fx*k)+'px'; video.style.top=(cy - fy*k)+'px';
};
// fitCam: fill the box with the camera picture and keep the whole head in it. fx is where the
// face sits across the camera picture (0-1080; 540 is the middle) and fy is where the middle of
// the head sits down it (0-608; 304 is the middle). extra above 1 zooms in, which is how you
// make the head big: aim for a head about 450 px tall in a 790x660 window.
window.fitCam = function(video, boxW, boxH, fx=540, extra=1, fy=304){
  const k=Math.max(boxW/1080, boxH/608)*extra;
  const half=boxW/2/k; fx=Math.min(1080-half, Math.max(half, fx)); // never show an empty edge
  const halfH=boxH/2/k; fy=Math.min(608-halfH, Math.max(halfH, fy));
  frameCam(video, boxW, boxH, fx, fy, k, boxW/2, boxH/2);
  return k;
};

// ---- layout ----
// Scale a wrapper so the region src {x,y,w,h} of it lands inside the box dst {x,y,w,h}, centred.
// Use it to fit a visual drawn at any size into the stage zone.
window.placeVis = function(id,src,dst){
  const s=Math.min(dst.w/src.w,dst.h/src.h);
  const tx=dst.x+(dst.w-src.w*s)/2-src.x*s, ty=dst.y+(dst.h-src.h*s)/2-src.y*s;
  gsap.set('#'+id,{x:tx,y:ty,scale:s,transformOrigin:'0 0'}); return s;
};

// ---- hand-drawn lines (for sketch-style visuals) ----
// repeatable random numbers: the same seed always gives the same wobble
window.rng = function(seed){ let s=seed>>>0||1; return ()=>{ s^=s<<13; s^=s>>>17; s^=s<<5; return ((s>>>0)%100000)/100000; }; };
// an SVG path that goes over a line of points twice with a little wobble
window.roughLine = function(pts, seed=1, wob=3){
  const r=rng(seed); let d='';
  for(let pass=0;pass<2;pass++){
    d+=`M${(pts[0][0]+(r()-.5)*wob).toFixed(1)} ${(pts[0][1]+(r()-.5)*wob).toFixed(1)} `;
    for(let i=1;i<pts.length;i++){
      const [x0,y0]=pts[i-1],[x1,y1]=pts[i];
      const mx=(x0+x1)/2+(r()-.5)*wob*2, my=(y0+y1)/2+(r()-.5)*wob*2;
      d+=`Q${mx.toFixed(1)} ${my.toFixed(1)} ${(x1+(r()-.5)*wob).toFixed(1)} ${(y1+(r()-.5)*wob).toFixed(1)} `;
    }
  }
  return d;
};
window.roughRect = (x,y,w,h,seed,wob) => roughLine([[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]],seed,wob);
window.roughEllipse = function(cx,cy,rx,ry,seed=1,wob=3){
  const r=rng(seed); let d='';
  for(let pass=0;pass<2;pass++){ const st=r()*0.6, n=28;
    for(let i=0;i<=n+2;i++){ const a=st+i/n*Math.PI*2*(1.04+pass*0.03), j=1+(r()-.5)*0.05;
      const x=cx+Math.cos(a)*rx*j, y=cy+Math.sin(a)*ry*j; d+=(i?'L':'M')+x.toFixed(1)+' '+y.toFixed(1)+' '; } }
  return d;
};
// make an SVG path draw itself, starting at time t
window.drawOn = function(tl, path, t, dur=0.6, ease='power1.inOut'){
  const L = path.getTotalLength ? path.getTotalLength() : 2000;
  path.style.strokeDasharray = L; path.style.strokeDashoffset = L;
  tl.to(path,{strokeDashoffset:0,duration:dur,ease},t);
};
})();
