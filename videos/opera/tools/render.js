const {chromium}=require('playwright'); const {spawn}=require('child_process');
(async()=>{const [a,b,out]=[Number(process.argv[2]),Number(process.argv[3]),process.argv[4]]; const FPS=30;
const br=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]});
const pg=await br.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1.5});
await pg.goto('http://127.0.0.1:8765/scenes/built.html'); await pg.waitForFunction('window.READY===true',null,{timeout:180000});
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now();
for(let i=a;i<b;i++){await pg.evaluate(`window.seek(${i/FPS})`); const buf=await pg.screenshot({type:'jpeg',quality:93});
  if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r));
  if(i%150==0) console.log(out,i,'/',b,((Date.now()-t0)/1000).toFixed(0)+'s');}
ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await br.close(); console.log('DONE',out)})();
