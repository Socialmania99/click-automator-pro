(() => {
  if (globalThis.__clickAutomator) return;
  globalThis.__clickAutomator=true;
  let state='Idle', controller, steps=[], last=0, pointer=null, cleanup=()=>{}, completed=0, message='Ready';
  const history=[];
  const limit=2000;
  const settings=(value,min,max,name)=>{
    const n=Number(value);
    if(!Number.isFinite(n)||n<min||n>max) throw Error('Invalid '+name);
    return n;
  };
  function stop(reason='Stopped'){
    if(state==='Idle') return;
    controller?.abort(); cleanup(); cleanup=()=>{};
    history.unshift({time:new Date().toLocaleTimeString(),mode:state,result:reason,cycles:completed});
    history.splice(30);state='Idle';message=reason;
  }
  document.addEventListener('pointermove',e=>{if(e.isTrusted) pointer=[e.clientX,e.clientY];},{passive:true,capture:true});
  document.addEventListener('keydown',e=>{if(e.isTrusted && e.key==='Escape' && state!=='Idle') stop();},true);
  window.addEventListener('pagehide',()=>stop('Page closed'));
  const wait=(ms,signal)=>new Promise((resolve,reject)=>{
    signal.throwIfAborted();
    const abort=()=>{clearTimeout(t);reject(Error('Stopped'));};
    const t=setTimeout(()=>{signal.removeEventListener('abort',abort);resolve();},ms);
    signal.addEventListener('abort',abort,{once:true});
  });
  function selector(el){
    if(el.id && document.getElementById(el.id)===el) return '#'+CSS.escape(el.id);
    const path=[];
    while(el && el!==document.documentElement){
      path.unshift(el.localName+':nth-child('+(Array.prototype.indexOf.call(el.parentElement.children,el)+1)+')');el=el.parentElement;
    }
    return 'html > '+path.join(' > ');
  }
  const privateField=el=>el.closest('input[type=password],input[autocomplete*=password],input[autocomplete^=cc-],input[autocomplete=one-time-code]');
  function capture(mode,options={}){
    steps=[]; completed=0;state=mode;message=mode==='Picking'?'Click targets, then press Esc':'Recording this page';
    last=performance.now();
    const types=mode==='Picking'?['click']:['click','auxclick','change','scroll','keydown','keyup','pointermove'];
    let moved=0;
    const listen=e=>{
      if(!e.isTrusted||state!==mode) return;
      const el=e.target instanceof Element?e.target:document.documentElement;
      if((e.type==='pointermove' && options.movement==='Off') || ((e.type.startsWith('key') || e.type==='change') && options.keyboard==='Off')) return;
      if(privateField(el)||e.key==='Escape') return;
      let step={selector:selector(el)};
      if(mode==='Picking'){e.preventDefault();e.stopImmediatePropagation();step.type='click';}
      else if(e.type==='change'){
        if(!el.matches('textarea,select,input:is([type=text],[type=search],[type=email],[type=url],[type=tel],:not([type]))'))return;
        step={...step,type:'fill',value:el.value};
      }else if(e.type==='scroll') step={...step,type:'scroll',x:el===document.documentElement?scrollX:el.scrollLeft,y:el===document.documentElement?scrollY:el.scrollTop};
      else if(e.type==='pointermove'){
        if(performance.now()-moved<150)return;
        moved=performance.now();step={...step,type:'move',x:e.clientX,y:e.clientY};
      }else if(e.type.startsWith('key')){
        if(el.matches('input,textarea,[contenteditable]')||e.key.length===1)return;
        step={...step,type:e.type,key:e.key};
      }else step={...step,type:'click',button:e.button};
      const now=performance.now();step.delay=steps.length?Math.round(now-last):0;last=now;steps.push(step);
      if(steps.length>=limit)stop('Step limit reached');
    };
    types.forEach(type=>document.addEventListener(type,listen,true));
    cleanup=()=>types.forEach(type=>document.removeEventListener(type,listen,true));
  }
  async function action(step,c,signal){
    let point=c.follow?pointer:[Number(c.x),Number(c.y)];
    let el=step.selector?document.querySelector(step.selector):null;
    if(step.selector&&!el)throw Error('Target no longer exists: '+step.selector);
    if(el){const r=el.getBoundingClientRect();point=[r.left+r.width/2,r.top+r.height/2];}
    if(!point)throw Error('Move the pointer inside the target page first.');
    const [x,y]=point.map(v=>v+(Math.random()*2-1)*Number(c.jitter||0));
    el ||= document.elementFromPoint(x,y);
    if(!el||privateField(el))throw Error('Target unavailable or protected.');
    if(step.type==='fill'){
      if(!el.matches('input,textarea,select')||el.matches('input[type=file]'))throw Error('Invalid form target');
      el.value=step.value; for(const name of ['input','change'])el.dispatchEvent(new Event(name,{bubbles:true}));return;
    }
    if(step.type==='scroll'){(el===document.documentElement?window:el).scrollTo(step.x,step.y);return;}
    if(['keydown','keyup'].includes(step.type)){el.dispatchEvent(new KeyboardEvent(step.type,{key:step.key,bubbles:true}));return;}
    const opts={bubbles:true,cancelable:true,view:window,clientX:x,clientY:y,button:Number(step.button??c.button??0)};
    const emit=(type,extra={})=>el.dispatchEvent(new MouseEvent(type,{...opts,...extra}));
    if(step.type==='move'){emit('mousemove',{clientX:step.x,clientY:step.y});return;}
    if(step.type!=='click')throw Error('Unsupported step');
    const kind=step.action||c.action;
    const times=kind==='Double'?2:1;
    for(let n=1;n<=times;n++){
      signal.throwIfAborted();emit('mousedown',{detail:n});
      try{if(kind==='Hold')await wait(settings(step.hold??c.hold,1,60000,'hold'),signal);}finally{emit('mouseup',{detail:n});}
      signal.throwIfAborted();emit(opts.button===0?'click':opts.button===2?'contextmenu':'auxclick',{detail:n});
    }
    if(times===2)emit('dblclick',{detail:2});
  }
  function run(c){
    if(!c)throw Error('Save your controls in the popup first.');
    const delay=settings(c.interval,1,86400000,'interval'),speed=settings(c.speed,.5,10,'speed');
    const count=settings(c.count,1,1000000,'repeat count'),duration=settings(c.duration,1,86400,'duration');
    const start=settings(c.start,0,60000,'start delay'),offset=settings(c.offset,0,86400000,'offset');
    settings(c.jitter,0,1000,'position variation');settings(c.hold,1,60000,'hold duration');
    let list=c.mode==='Single click'?[{type:'click'}]:c.steps;
    if(!Array.isArray(list)||!list.length||list.length>limit)throw Error('Add or record at least one step (maximum 2,000).');
    controller=new AbortController();const signal=controller.signal;
    state='Running';completed=0;message='Starting';
    (async()=>{
      let timeout;
      try{
        await wait(start,signal);
        if(c.repeat==='Duration')timeout=setTimeout(()=>{if(!signal.aborted)stop('Duration complete');},duration*1000);
        do{
          for(const step of list){
            if(c.mode==='Recording')await wait(settings(step.delay??0,0,86400000,'step delay')/speed,signal);
            await action(step,c,signal);
            if(c.mode!=='Recording')await wait(Math.max(1,settings(step.interval??delay,1,86400000,'interval')+(Math.random()*2-1)*offset),signal);
          }
          completed++;
          if(c.mode==='Recording')await wait(1,signal);
        }while(c.repeat!=='Count'||completed<count);
        stop('Completed');
      }catch(e){if(!signal.aborted)stop(e.message);}finally{clearTimeout(timeout);}
    })();
  }
  chrome.runtime.onMessage.addListener((m,s,reply)=>{
    try{
      if(m.cmd==='stop')stop();
      else if(m.cmd==='clear')history.length=0;
      else if(m.cmd!=='status'){
        if(state!=='Idle')throw Error('Stop the current operation first.');
        if(m.cmd==='run')run(m.config);
        else if(m.cmd==='pick'||m.cmd==='record')capture(m.cmd==='pick'?'Picking':'Recording',m.config);
      }
      reply({state,message,completed,history,steps:m.cmd==='collect'?steps:undefined,total:steps.length});
    }catch(e){reply({error:e.message});}
  });
})();
