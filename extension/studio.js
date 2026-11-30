const $=id=>document.getElementById(id);
const modes=['Single click','Multi-target','Recording'];
const fields=[
 ['click','button','Mouse button',['Left','Middle','Right']],
 ['click','action','Action',['Single','Double','Hold']],
 ['click','position','Position',['Follow pointer','Fixed point']],
 ['click','x','Viewport X',0,0,100000],['click','y','Viewport Y',0,0,100000],
 ['click','hold','Hold (ms)',250,1,60000],['click','jitter','Position offset (px)',0,0,1000],
 ['limits','interval','Interval (ms)',100,1,86400000],['limits','offset','Random offset (ms)',0,0,86400000],
 ['limits','repeat','Repeat',['Count','Duration','Continuous']],['limits','count','Cycles',1,1,1000000],
 ['limits','duration','Duration (s)',60,1,86400],['limits','start','Start delay (ms)',1000,0,60000],
 ['limits','keyboard','Record form edits and keys',['On','Off']],['limits','movement','Record mouse movement',['Off','On']],
 ['limits','speed','Replay speed',['0.5','1','2','5','10']]
];
let mode=modes[0], lists={'Multi-target':[],Recording:[]}, cache='', alertUntil=0;
const say=s=>{alertUntil=Date.now()+4000;$('state').textContent=s;};
const call=async(cmd,extra={})=>{
 const r=await chrome.runtime.sendMessage({cmd,...extra});
 if(r?.error)throw Error(r.error);return r.data;
};
const bind=(id,fn)=>$(id).onclick=()=>Promise.resolve().then(fn).catch(e=>say(e.message));
function config(){
 const c={mode,steps:lists[mode]||[]};
 for(const [,id,,spec] of fields)c[id]=Array.isArray(spec)?$(id).value:Number($(id).value);
 c.follow=c.position==='Follow pointer';c.button=$('button').selectedIndex;
 return c;
}
async function save(){await chrome.storage.local.set({config:config(),lists});}
function render(){
 for(const b of document.querySelector('.tabs').children)b.setAttribute('aria-pressed',b.textContent===mode);
 $('workflow').hidden=mode===modes[0];$('capture').textContent=mode==='Recording'?'Record page':'Pick targets';
 $('steps').replaceChildren();
 (lists[mode]||[]).forEach((s,i)=>{
  const li=document.createElement('li');li.textContent=s.type+' · '+(s.selector||'pointer');
  if(mode==='Multi-target'){
   const edit=document.createElement('details'), title=document.createElement('summary');title.textContent='Edit target';edit.append(title);
   for(const [key,label,choices] of [['action','Action',['Single','Double','Hold']],['button','Button',['Left','Middle','Right']],['interval','Interval (ms)',null],['hold','Hold (ms)',null]]){
    const field=document.createElement('label');field.textContent=label;const ctrl=document.createElement(choices?'select':'input');
    if(choices){for(const v of choices)ctrl.add(new Option(v,v));if(key==='button')ctrl.selectedIndex=s.button??config().button;else ctrl.value=s.action||config().action;}
    else{ctrl.type='number';ctrl.min=1;ctrl.value=s[key]??config()[key];}ctrl.onchange=async()=>{s[key]=key==='button'?ctrl.selectedIndex:choices?ctrl.value:Number(ctrl.value);await save();};field.append(ctrl);edit.append(field);
   }li.append(edit);
  }
  for(const [name,delta] of [['↑',-1],['↓',1],['×',0]]){
   const b=document.createElement('button');b.textContent=name;b.ariaLabel=({ '↑':'Move up','↓':'Move down','×':'Remove'})[name]+' step '+(i+1);
   b.onclick=async()=>{const list=lists[mode];if(!delta)list.splice(i,1);else if(list[i+delta])[list[i],list[i+delta]]=[list[i+delta],list[i]];render();await save();};li.append(b);
  }$('steps').append(li);
 });
}
function appearance(t){
 document.documentElement.dataset.theme=t;$('theme').textContent=t==='dark'?'☀':'☾';$('theme').ariaLabel='Switch to '+(t==='dark'?'light':'dark')+' mode';$('theme').title=$('theme').ariaLabel;
}
async function refresh(){
 try{const s=await call('status');$('target').textContent='Target · '+s.target;
 if(Date.now()>alertUntil)$('state').textContent=s.state+' · '+(s.state==='Recording'||s.state==='Picking'?s.total+' steps':s.message);
 const key=JSON.stringify(s.history);if(key!==cache){cache=key;$('history').replaceChildren(...s.history.map(r=>{const li=document.createElement('li');li.textContent=r.time+' · '+r.result+' · '+r.cycles+' cycles';return li;}));}
 }catch(e){$('target').textContent=e.message;}
}
async function init(){
 const data=await chrome.storage.local.get(['theme','config','lists']);appearance(data.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
 chrome.storage.onChanged.addListener(ch=>{if(ch.theme)appearance(ch.theme.newValue);});
 bind('theme',()=>chrome.storage.local.set({theme:document.documentElement.dataset.theme==='dark'?'light':'dark'}));
 for(const [group,id,title,spec,min,max] of fields){
  const label=document.createElement('label');label.textContent=title;
  const el=document.createElement(Array.isArray(spec)?'select':'input');el.id=id;
  if(Array.isArray(spec))for(const val of spec)el.add(new Option(val,val));
  else{el.type='number';el.min=min;el.max=max;el.value=spec;}
  if(id==='speed')el.value='1';
  if(data.config?.[id]!=null){if(id==='button')el.selectedIndex=data.config[id];else el.value=data.config[id];}
  el.onchange=save;label.append(el);$(group).append(label);
 }
 mode=data.config?.mode||mode;lists=data.lists||lists;
 for(const name of modes){const b=document.createElement('button');b.textContent=name;b.onclick=async()=>{mode=name;render();await save();};document.querySelector('.tabs').append(b);}
 render();bind('expand',()=>chrome.tabs.create({url:chrome.runtime.getURL('dashboard.html')}));
 bind('run',async()=>{await save();await call('run',{config:config()});await refresh();});
 bind('stop',async()=>{await call('stop');await refresh();});bind('clear',async()=>{await call('clear');await refresh();});
 bind('capture',async()=>{await call(mode==='Recording'?'record':'pick',{config:config()});say('Use the target page. Press Esc when finished.');if(document.body.classList.contains('popup'))window.close();});
 bind('collect',async()=>{const s=await call('collect');if(!s.steps?.length)throw Error('No captured steps. Finish capture with Esc first.');lists[mode]=s.steps;render();await save();say('Captured steps saved');});
 bind('load',()=>$('file').click());
 $('file').onchange=async()=>{try{const f=$('file').files[0];if(!f)return;if(f.size>2000000)throw Error('File exceeds 2 MB');const obj=JSON.parse(await f.text());
 if(obj.format!=='click-automator-browser-1'||!modes.slice(1).includes(obj.mode)||!Array.isArray(obj.steps)||obj.steps.length>2000||obj.steps.some(s=>!s||!['click','fill','scroll','move','keydown','keyup'].includes(s.type)||typeof s.selector!=='string'))throw Error('Invalid browser workflow');
 mode=obj.mode;lists[mode]=obj.steps;render();await save();say('Workflow imported');}catch(e){say(e.message);}finally{$('file').value='';}};
 bind('save',()=>{const blob=new Blob([JSON.stringify({format:'click-automator-browser-1',mode,steps:lists[mode]},null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='browser-workflow.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);});
 if(document.body.classList.contains('popup'))await call('attach').catch(e=>say(e.message));
 await refresh();setInterval(refresh,1000);
}
init().catch(e=>say(e.message));
