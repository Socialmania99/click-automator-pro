const session = chrome.storage.session;
async function route(m) {
  if (m.cmd === 'attach') {
    const [tab] = await chrome.tabs.query({active:true,currentWindow:true});
    if (!tab || !/^https?:/.test(tab.url || '')) throw Error('Open an HTTP or HTTPS webpage, then open the extension there.');
    await chrome.scripting.executeScript({target:{tabId:tab.id},files:['runner.js']});
    const old = (await session.get('target')).target;
    if (old && old.id !== tab.id) await chrome.tabs.sendMessage(old.id,{cmd:'stop'}).catch(()=>{});
    await session.set({target:{id:tab.id,title:tab.title || 'Selected tab'}});
    return tab.title;
  }
  const target = (await session.get('target')).target;
  if (!target) throw Error('Open the extension on the webpage you want to automate.');
  const result = await chrome.tabs.sendMessage(target.id,m).catch(()=>{throw Error('The page changed or closed. Open the extension on the target page again.');});
  if (result.error) throw Error(result.error);
  return {...result,target:target.title};
}
chrome.runtime.onMessage.addListener((m,s,reply)=>{
  if (s.tab && !s.url?.startsWith(chrome.runtime.getURL(''))) return;
  route(m).then(data=>reply({data}),e=>reply({error:e.message}));
  return true;
});
chrome.commands.onCommand.addListener(async cmd=>{
  try {
    if (cmd==='stop') await route({cmd});
    else {
      const state=await route({cmd:'status'});
      const {config}=await chrome.storage.local.get('config');
      await route(state.state==='Idle'?{cmd:'run',config}:{cmd:'stop'});
    }
  } catch(e){console.warn(e.message);}
});

function toolbarTheme(theme) {
  return chrome.action.setIcon({path: theme === 'light' ? 'logo-light.png' : 'logo-dark.png'});
}
chrome.storage.onChanged.addListener((changes, area) => {
  if (area === 'local' && changes.theme) toolbarTheme(changes.theme.newValue);
});
chrome.runtime.onStartup.addListener(async () => toolbarTheme((await chrome.storage.local.get('theme')).theme));
