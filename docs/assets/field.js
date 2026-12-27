/* Perspective dot waves, independent depth layers, and pointer illumination. */
(() => {
  const hero = document.querySelector('.hero');
  const canvas = document.querySelector('#field');
  const ctx = canvas.getContext('2d');
  const prefers = matchMedia('(prefers-reduced-motion: reduce)');
  const toggle = document.getElementById('motion');
  let paused = prefers.matches, visible = true, time = 0, frame = 0, then = 0, lastPaint = 0;
  let W,H,dpr,light,mobile,ox=0,oy=0,x=0,y=0;
  let seed = 56;
  function rand(){seed = (seed*16807)%2147483647;return seed/2147483647;}
  const sparks = Array.from({length:175},()=>[rand(),rand(),rand(),rand()]);
  function dimensions() {
    W=hero.clientWidth; H=hero.clientHeight; mobile=W<=790;
    dpr=Math.min(2,window.devicePixelRatio || 1);
    canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
    ctx?.setTransform(dpr,0,0,dpr,0,0);
    light=document.documentElement.dataset.theme==='light';
    draw(); wake();
  }
  function draw(){
    if(!ctx || !W || !H) return;
    ctx.clearRect(0,0,W,H);
    const t=time*.00034;
    const warm=light?'#d74709':'#ff772d';
    const hot=light?'#fa6212':'#ffaf69';
    const fade=u=>mobile?1:Math.min(1,Math.max(.0,(u-.15)*1.65));
    const xx=x*W*.5+W*.5, yy=y*H*.5+H*.5;
    const cut=mobile?H*.48:0, h=H-cut;
    for(const [u,v,z,r] of sparks){
      const a=u*W + x*25*z, b=cut+v*h+Math.sin(t*1.6+34*u)*6*z + y*18*z;
      const shine=Math.max(0,1-Math.hypot(xx-a,yy-b)/180);
      const size=.55+z*1.65+shine;
      ctx.fillStyle= r>.85 ? hot : warm;
      ctx.globalAlpha=(.25+.6*r+.13*Math.sin(t*3+v*19))*fade(u);
      if(z>.94){
        ctx.fillRect(a-4,b,9,1); ctx.fillRect(a,b-4,1,9);
      }else{
        if(r>.91){ctx.shadowBlur=7;ctx.shadowColor=warm;}
        ctx.fillRect(a,b,size,size);ctx.shadowBlur=0;
      }
    }
    // Sweep a tilted sine surface past the lower edge of the illustration.
    const cols = Math.ceil(W/7.5), rows=mobile?26:37;
    for (let j=0;j<rows;j++){
      const q=j/(rows-1);
      const height = (.18+.32*q);
      const depth = .6+q*.57;
      ctx.fillStyle=j%8===1?hot:warm;
      for(let i=-5;i<=cols+5;i++){
        const u=i/cols;
        const a=u*W+x*24*depth+q*21;
        const wave = Math.sin(8.7*u+q*2.1+t*.82+1.7)+.47*Math.sin(17*u-q*1.8-t*.48-.8);
        const b=cut + h*(.69 + q*.35 + wave*height*.36 - .17*Math.exp(-Math.pow((u-.98)*5,2)))+y*17*depth;
        if (b>H || a<0 || a>W) continue;
        const delta=(xx-a)**2+(yy-b)**2;
        const bloom=Math.max(0,1-delta/34000);
        const f=mobile ? .68 : Math.min(1,Math.max(.06,(u-.19)*1.76));
        const alpha=(.14 +.42*Math.pow(Math.cos(q*5+4.2*u+t*.4),2)+.3*bloom)*f;
        ctx.globalAlpha=Math.min(1,alpha*(light ? .76 : 1));
        const size = (.88+q*.8+.65*bloom)*(1-.1*wave);
        ctx.fillRect(a,b,size,size);
      }
    }
    ctx.globalAlpha=1;
  }
  function layers(){
    const sx=mobile?15:30, sy=mobile?12:22;
    const props={'--dx': (x*sx).toFixed(2)+'px','--dy':(y*sy).toFixed(2)+'px','--rx':(-y*11).toFixed(2)+'deg','--ry':(x*14).toFixed(2)+'deg','--mx':((x+1)*50).toFixed(2)+'%','--my':((y+1)*50).toFixed(2)+'%'};
    for(const k in props)hero.style.setProperty(k,props[k]);
  }
  function tick(now) {
    frame=0;
    if(paused || !visible || document.hidden)return;
    const dt=Math.min(64,now-then);
    then=now; time+=dt;
    const lag=1-Math.exp(-dt/80);
    if(Math.abs(ox-x)+Math.abs(oy-y)>.0007){
      x+=(ox-x)*lag; y+=(oy-y)*lag;
      layers();
    }
    if(now-lastPaint>=32){ draw();lastPaint=now; }
    frame=requestAnimationFrame(tick);
  }
  function wake(){
    if(!frame && visible && !paused && !document.hidden){
      then=performance.now();
      frame=requestAnimationFrame(tick);
    }
  }
  function track(e){
    if(paused || !visible)return;
    const r=hero.getBoundingClientRect();
    const clamp=v=>Math.max(-1,Math.min(1,v));
    ox=clamp((e.clientX-r.left)/W*2-1);
    oy=clamp((e.clientY-r.top)/H*2-1);
    wake();
  }
  function rest(){ox=0;oy=0;}
  function motion(off){
    paused=off;
    hero.classList.toggle('paused',paused);
    toggle.setAttribute('aria-pressed',String(paused));
    toggle.title=paused?'Resume background motion':'Pause background motion';
    toggle.setAttribute('aria-label',toggle.title);
    if(paused){x=y=ox=oy=0;layers();draw();}
    else wake();
  }
  hero.addEventListener('pointermove',track,{passive:true});
  hero.addEventListener('pointerdown',track,{passive:true});
  hero.addEventListener('pointerleave',rest);
  hero.addEventListener('pointercancel',rest);
  window.addEventListener('blur',rest);
  toggle.addEventListener('click',()=>motion(!paused));
  prefers.addEventListener('change',e=>motion(e.matches));
  document.addEventListener('visibilitychange',wake);
  window.addEventListener('appearance',dimensions);
  if('ResizeObserver' in window) new ResizeObserver(dimensions).observe(hero);
  else addEventListener('resize',dimensions);
  if('IntersectionObserver' in window) new IntersectionObserver(([entry])=>{
    visible=entry.isIntersecting;
    wake();
  }).observe(hero);
  dimensions();motion(paused);
})();
