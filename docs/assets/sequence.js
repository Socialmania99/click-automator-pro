/* A local visual demo only. No events leave the preview. */
(() => {
  const $ = s => document.querySelector(s);
  const panel = $('.instrument'), plot = $('.plot');
  const form = $('#sequence'), play = $('#play'), label = $('#play span'), delay = $('#interval');
  const reset = $('#reset'), result = $('#result'), marker = $('.runner');
  const points = [...document.querySelectorAll('.point')];
  const defaults = [[17,67],[48,27],[82,62]];
  let positions = defaults.map(p=>p.slice()), timer=null, drag=null, changed=false;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  play.disabled = false;
  function draw(){
    positions.forEach(([x,y],i) => {
      points[i].style.left = x+'%';
      points[i].style.top = y+'%';
    });
    $('.plot-path polyline').setAttribute('points',positions.map(pair=>pair.join(',')).join(' '));
  }
  function move(i,x,y) {
    const w=plot.clientWidth, h=plot.clientHeight;
    const clamp = (v,size) => Math.min(100-2700/size,Math.max(2700/size,v));
    x=clamp(x,w);y=clamp(y,h);
    if(positions.some(([px,py],n)=>n!==i && Math.hypot((x-px)*w,(y-py)*h)<5000)) return;
    positions[i]=[x,y]; changed=true;
    draw();
  }
  function report(i){
    if(changed) result.textContent='Target '+(i+1)+' · X '+Math.round(positions[i][0])+'% · Y '+Math.round(positions[i][1])+'%';
    changed=false;
  }
  points.forEach((p,i)=>{
    p.addEventListener('pointerdown',e=>{
      if(timer!==null||drag||e.button!==0)return;
      drag={id:e.pointerId,rect:plot.getBoundingClientRect()};
      p.setPointerCapture(e.pointerId);
    });
    p.addEventListener('pointermove',e=>{
      if(!drag || drag.id!==e.pointerId || timer!==null) return;
      const r=drag.rect;
      move(i,100*(e.clientX-r.left)/r.width,100*(e.clientY-r.top)/r.height);
    });
    p.addEventListener('lostpointercapture',e=>{
      if(drag?.id===e.pointerId){drag=null; report(i);}
    });
    p.addEventListener('keydown',e=>{
      const dist=e.shiftKey?5:1;
      const dirs={ArrowRight:[dist,0],ArrowLeft:[-dist,0],ArrowUp:[0,-dist],ArrowDown:[0,dist]};
      const dir=dirs[e.key];
      if(!dir || timer!==null)return;
      e.preventDefault();
      move(i,positions[i][0]+dir[0],positions[i][1]+dir[1]);report(i);
    });
  });
  function end(message){
    clearTimeout(timer);
    timer=null;
    panel.classList.remove('playing');
    points.forEach(p=>{p.disabled = false; p.classList.remove('lit');});
    marker.hidden=true;
    delay.disabled=false;
    label.textContent='Play sequence';
    result.textContent=message;
  }
  reset.onclick=()=>{
    drag=null;
    positions=defaults.map(p=>p.slice());delay.value='500';draw();
    end('Three targets · one cycle');
  };
  form.addEventListener('submit',e=>{
    e.preventDefault();
    if(timer!==null){end('Preview stopped');return;}
    drag=null;delay.disabled=true;
    panel.classList.add('playing');
    points.forEach(p=>p.disabled=true);
    label.textContent='Stop preview';
    marker.hidden=false;
    marker.style.transition='none';
    let i=0;
    const ms=Number(delay.value);
    function tick(){
      if(i===3){end('Cycle complete · 3 targets visited');return;}
      if(i>0 && !reduced.matches) marker.style.transition='left '+ms*.33+'ms ease, top '+ms*.33+'ms ease';
      marker.style.left=positions[i][0]+'%';
      marker.style.top=positions[i][1]+'%';
      points.forEach((p,n)=>p.classList.toggle('lit',n===i));
      result.textContent='Playing · target '+(++i)+' of 3';
      timer=setTimeout(tick,ms);
    }
    tick();
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && timer!==null)end('Preview stopped');
  });
})();
