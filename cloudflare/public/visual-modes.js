// These are visual easter eggs only; they do not authenticate or change shared data.
(()=>{
  const key='treeVisualMode', modes=['matrix','snow','retro','cyberpunk','noir'];
  let canvas,ctx,scenery,frame=0,particles=[],last=0,mode='';
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  function resize(){if(!canvas)return;canvas.width=innerWidth;canvas.height=innerHeight;particles=[]}
  function draw(t){
    if(!canvas||document.hidden)return;
    if(t-last<50&&!reduced.matches){frame=requestAnimationFrame(draw);return}last=t;
    const w=canvas.width,h=canvas.height;ctx.clearRect(0,0,w,h);
    if(mode==='matrix'){
      ctx.font='15px monospace';ctx.textAlign='center';
      if(!particles.length)for(let x=12;x<w;x+=28)particles.push({x,y:Math.random()*h,s:2+Math.random()*3});
      for(const p of particles){for(let i=0;i<6;i++){ctx.fillStyle=i?'rgba(35,255,110,'+(.4-i*.055)+')':'rgba(195,255,208,.9)';ctx.fillText('01アイウエオカキクケコ'[Math.floor(Math.random()*12)],p.x,p.y-i*18)}p.y+=p.s;if(p.y>h+110)p.y=-20}
    }else if(mode==='snow'){
      if(!particles.length)for(let i=0;i<Math.min(320,Math.max(120,Math.floor(w*h/1800)));i++)particles.push({x:Math.random()*w,y:Math.random()*h,r:.7+Math.random()*3.5,s:2+Math.random()*5});
      ctx.lineCap='round';for(const p of particles){ctx.strokeStyle='rgba(235,250,255,.72)';ctx.lineWidth=p.r;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(p.x-p.s*2,p.y-p.s*1.1);ctx.stroke();p.x+=p.s*2;p.y+=p.s*1.1;if(p.y>h+12||p.x>w+20){p.y=Math.random()*h*.35-20;p.x=-20+Math.random()*w*.8}}
    }
    if(!reduced.matches)frame=requestAnimationFrame(draw);
  }
  function apply(next){
    mode=modes.includes(next)?next:'';cancelAnimationFrame(frame);frame=0;
    if(canvas){canvas.remove();canvas=null;ctx=null}if(scenery){scenery.remove();scenery=null}particles=[];last=0;
    if(mode)document.body.dataset.visualMode=mode;else delete document.body.dataset.visualMode;
    try{if(mode)localStorage.setItem(key,mode);else localStorage.removeItem(key)}catch(e){}
    if(mode){scenery=document.createElement('div');scenery.id='visualModeScenery';scenery.setAttribute('aria-hidden','true');document.body.append(scenery)}
    window.dispatchEvent(new Event('treevisualmodechange'));
    if(mode==='matrix'||mode==='snow'){canvas=document.createElement('canvas');canvas.id='visualModeOverlay';canvas.setAttribute('aria-hidden','true');document.body.append(canvas);ctx=canvas.getContext('2d');if(ctx){resize();draw(performance.now())}}
  }
  addEventListener('resize',()=>{if(canvas){resize();if(reduced.matches)draw(performance.now())}});
  document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(frame);frame=0}else if(canvas){cancelAnimationFrame(frame);draw(performance.now())}});
  window.applyVisualCode=(code)=>{let v=String(code).trim().toLowerCase();if(!modes.includes(v)&&v!=='reset')return false;apply(v==='reset'?'':v);return true};
  let saved='';try{saved=localStorage.getItem(key)||''}catch(e){}if(modes.includes(saved))apply(saved);
})();
