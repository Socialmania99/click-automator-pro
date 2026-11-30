ObjC.import('Cocoa');
ObjC.import('CoreGraphics');
const app=Application.currentApplication();
app.includeStandardAdditions=true;
function ask(title,initial){
    return app.displayDialog(title,{withTitle:'Click Automator Pro v2.0',defaultAnswer:initial,buttons:['Cancel','Continue'],defaultButton:'Continue'}).textReturned.trim();
}
function integer(text,min,max){
    if(!/^\d+$/.test(text)||Number(text)<min||Number(text)>max) throw Error('Enter a whole number from '+min+' to '+max+'.');
    return Number(text);
}
function pause(ms){
    const end=Date.now()+ms;
    while(Date.now()<end){
        if($.CGEventSourceKeyState(1,53))return false;
        delay(Math.min(.03,Math.max(0,(end-Date.now())/1000)));
    }
    return true;
}
function run(){
    try{
        if(!$.CGPreflightPostEventAccess()){
            $.CGRequestPostEventAccess();
            app.displayAlert('Accessibility permission required',{message:'Allow input control for this application or its scripting host in System Settings, then reopen Click Automator Pro.'});return;
        }
        const mode=app.chooseFromList(['Follow pointer','Ordered screen points'],{withPrompt:'Choose how to target clicks',defaultItems:['Follow pointer']});
        if(!mode)return;
        const points=mode[0]==='Follow pointer'?[null]:ask('Enter points as x,y pairs separated by semicolons. Coordinates start at the top left of the primary display.','300,400;500,400').split(';').map(pair=>{
            if(!/^\s*-?\d+\s*,\s*-?\d+\s*$/.test(pair))throw Error('Each point needs two integer coordinates.');
            const [x,y]=pair.split(',').map(Number);return $.CGPointMake(x,y);
        });
        const selected=app.chooseFromList(['Left','Middle','Right'],{withPrompt:'Mouse button',defaultItems:['Left']});if(!selected)return;
        const [button,down,up]=({Left:[0,1,2],Right:[1,3,4],Middle:[2,25,26]})[selected[0]];
        const interval=integer(ask('Interval in milliseconds','500'),10,86400000);
        const cycles=integer(ask('Number of cycles','1'),1,1000000);
        app.displayDialog('Click Start, then switch to the target within three seconds. Hold Escape to stop.',{withTitle:'Click Automator Pro',buttons:['Cancel','Start'],defaultButton:'Start'});
        if(!pause(3000))return;
        for(let n=0;n<cycles;n++)for(const fixed of points){
            if($.CGEventSourceKeyState(1,53))return;
            const location=fixed||$.CGEventGetLocation($.CGEventCreate(null));
            for(const type of [down,up])$.CGEventPost(0,$.CGEventCreateMouseEvent(null,type,location,button));
            if(!pause(interval))return;
        }
        app.displayNotification('Completed '+cycles+' cycles.',{withTitle:'Click Automator Pro'});
    }catch(e){if(!String(e).includes('canceled')&&!String(e).includes('cancelled'))app.displayAlert('Run ended',{message:String(e)});}
}
