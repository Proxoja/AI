const {chromium}=require('playwright');
(async()=>{const ts=process.argv.slice(2).map(Number);
const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]});
const pg=await b.newPage({viewport:{width:720,height:1280},deviceScaleFactor:Number(process.env.DSF||1)}); const errs=[];
pg.on('console',m=>{if(['error','warning'].includes(m.type()))errs.push(m.text())}); pg.on('pageerror',e=>errs.push(String(e)));
await pg.goto('http://127.0.0.1:8765/scenes/built.html'); await pg.waitForFunction('window.READY===true',null,{timeout:180000}).catch(e=>console.log('TIMEOUT',errs));
for(const t of ts){const t0=Date.now(); await pg.evaluate(`window.seek(${t})`); await pg.screenshot({path:`out/prev_${t.toFixed(1).padStart(5,'0')}.png`}); console.log(t,'render',(Date.now()-t0)/1000,'s')}
console.log(errs.slice(0,10).join('\n')); await b.close()})();
