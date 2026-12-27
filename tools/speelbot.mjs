// Speelt de game zelf in headless Chrome: screenshots, een heel gevecht en een WebGL-snelheidsmeting. Geen npm nodig.
// Vooraf: python -m http.server 8765 --bind 127.0.0.1            (in de projectmap)
//         python -m http.server 8766 --bind 127.0.0.1 -d <map>   (map met webgl_proef.html als perf.html, plus gebied.glb uit blender/proef/gebied.py)
// node tools/speelbot.mjs <tijdelijke map> <uitmap>       CHROME=pad als Chrome ergens anders staat
import {spawn} from 'node:child_process';import fs from 'node:fs';
const [,, tmp, out]=process.argv, sl=ms=>new Promise(r=>setTimeout(r,ms));
const ch=spawn(process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9333','--user-data-dir='+tmp+'/chr2','--hide-scrollbars','--mute-audio','about:blank'],{stdio:'ignore'});
let t;for(let i=0;i<40&&!t;i++){await sl(250);try{t=(await(await fetch('http://127.0.0.1:9333/json')).json()).find(x=>x.type=='page')}catch{}}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const P={},errs=[];
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)P[m.id]?.(m);else if(m.method=='Runtime.exceptionThrown')errs.push(m.params.exceptionDetails.exception?.description?.slice(0,200))};
const C=(method,params={})=>new Promise(r=>{P[++id]=r;ws.send(JSON.stringify({id,method,params}))}),J=async x=>{const r=await C('Runtime.evaluate',{expression:`(async()=>{${x}})()`,awaitPromise:true,returnByValue:true});if(r.result.exceptionDetails)throw Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value};
const shot=async n=>fs.writeFileSync(`${out}/${n}.png`,Buffer.from((await C('Page.captureScreenshot',{format:'png'})).result.data,'base64'));
await C('Runtime.enable');await C('Page.enable');await C('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true});
const go=async u=>{await C('Page.navigate',{url:u});await sl(1200)};
await go('http://127.0.0.1:8765/index.html');await shot('game_start');
await J(`const mk={},t={};for(let i=0;i<14;i++)mk[i]=1;for(let i=0;i<7;i++)t[i]=1;const m=(id,sp)=>({id,sp,lv:15,sh:0,c:{par:0,brk:0,oer:0,win:0,perf:0},n:1});localStorage.setItem('morfjes2',JSON.stringify({v:2,t:Date.now(),at:10,mk,mon:[m(1,'plonsotter'),m(2,'knopbeer'),m(3,'smeulvos')],team:[1,2,3],seen:{plonsotter:1,knopbeer:1,smeulvos:1},got:{plonsotter:1,knopbeer:1,smeulvos:1},id:4,mute:true,tale:t,ar:0,tut:1,ht:1}))`);
await go('http://127.0.0.1:8765/index.html');await J(`document.querySelector('[data-go=w]').click()`);await sl(400);await shot('game_wild');
await J(`document.querySelector('[data-h]').click()`);await sl(1500);await J(`const h=document.querySelector('#hold');h.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));await new Promise(r=>setTimeout(r,1500));dispatchEvent(new PointerEvent('pointerup'))`);await shot('game_sluipen');
await go('http://127.0.0.1:8765/index.html');
await J(`document.querySelector('#go').click()`);await sl(1500);
const T0=Date.now();const p=J(`let fr=0,run=1,ring=0,max=0,l=performance.now();const t0=l;const f=t=>{fr++;max=Math.max(max,t-l);l=t;const r=document.querySelector('#ring'),c=document.querySelector('#rc');if(r&&r.style.display=='block'){const z=+c.getAttribute('r');if(z<44){ring++;r.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))}}if(run)requestAnimationFrame(f)};requestAnimationFrame(f);
let turns=0;while(performance.now()-t0<85000){await new Promise(r=>setTimeout(r,120));const o=document.querySelector('#ov');if(o.style.display=='block')break;const b=document.querySelector('#bot');if(!b||b.className=='off')continue;const x=document.querySelector('[data-sw]:not(:disabled)')||document.querySelector('[data-a=oer]:not(:disabled)')||document.querySelector('[data-a=el]:not(:disabled)')||document.querySelector('[data-a=tik]');if(x){x.click();turns++}}
run=0;const s=(performance.now()-t0)/1000;return{resultaat:document.querySelector('#ov h2')?.textContent,beurten:turns,ringen:ring,seconden:+s.toFixed(1),fps:+(fr/s).toFixed(1),langste_frame_ms:+max.toFixed(0)}`);
await sl(2600);await shot('game_gevecht');const r=await p;console.log('BOT',JSON.stringify(r));await shot('game_gewonnen');
await C('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:false});await go('http://127.0.0.1:8766/perf.html');console.log('GPU headless',JSON.stringify(await J(`return await run(780,1688)`)));
await J(`document.body.style.margin=0;document.getElementById('c').style.cssText='display:block;width:390px;height:844px'`);await sl(300);await shot('realtime_webgl');
await C('Emulation.setCPUThrottlingRate',{rate:4});console.log('4x tragere CPU',JSON.stringify(await J(`const c=document.createElement('canvas');document.getElementById('c').replaceWith(c);c.id='c';return await run(780,1688)`)));
console.log('fouten',JSON.stringify(errs));ws.close();ch.kill();process.exit(0)
