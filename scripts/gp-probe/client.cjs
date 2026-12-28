// Localhost only. Clients provide real synthetic Player objects, not clicks.
const fs=require('node:fs');
const {spawn}=require('node:child_process');
const {once}=require('node:events');
const {createBot}=require('mineflayer');
const [cwd,report,logfile]=process.argv.slice(2);
let log='',server;
const clients=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function note(m){console.log(m);fs.appendFileSync(report,m+'\n');}
async function until(test,what,ms=45000){
  const end=Date.now()+ms;
  while(Date.now()<end){
    if(log.includes('GP_PROBE_FAIL'))throw Error('Server-side listener probe failed');
    if(server.exitCode!==null)throw Error('Paper stopped unexpectedly');
    if(test())return;
    await sleep(100);
  }
  throw Error('Timeout '+what);
}
async function join(name,marker){
  const b=createBot({host:'127.0.0.1',port:25565,username:name,auth:'offline',version:'1.21.6',viewDistance:'tiny',physicsEnabled:false,hideErrors:true});
  clients.push(b);b.on('error',e=>console.log('Synthetic client:',e.message));b.on('kicked',e=>console.log('Synthetic client kicked; status evaluated from probe markers'));
  await until(()=>log.includes(marker),marker);
  note('PASS: '+marker+' (server-side events, not physical client clicks)');
  try{b.quit();}catch{}
}
async function run(){
  server=spawn('java',['-Xms512M','-Xmx3G','-jar','paper.jar','--nogui'],{cwd,stdio:['pipe','pipe','pipe']});
  for(const stream of [server.stdout,server.stderr])stream.on('data',d=>{log+=d.toString();fs.appendFileSync(logfile,d);});
  try{
    await until(()=>/Done \([0-9.,]+s\)! For help/.test(log),'Paper ready',340000);
    await join('LabOwner','GP_PROBE_OWNER_OK');
    await join('LabVisitor','GP_PROBE_VISITOR_OK');
    for(const line of log.split('\n').filter(x=>x.includes('GP_PROBE_PASS')))note(line);
    server.stdin.write('stop\n');const [rc]=await Promise.race([once(server,'exit'),sleep(90000).then(()=>[-1])]);
    if(rc!==0||!log.includes('Stopping server'))throw Error('Unclean stop');
    if(/\b(?:ERROR|FATAL)\]:/.test(log))throw Error('ERROR/FATAL in synthetic console');
    note('PASS: protection listener matrix and clean stop; client protocol and production stack not verified.');
  }finally{
    for(const b of clients)try{b.quit();}catch{}
    if(server.exitCode===null){
      server.stdin.write('stop\n');
      await Promise.race([once(server,'exit'),sleep(30000)]);
      if(server.exitCode===null){server.kill('SIGTERM');await Promise.race([once(server,'exit'),sleep(15000)]);}
      if(server.exitCode===null){server.kill('SIGKILL');await once(server,'exit');}
    }
  }
}
run().then(()=>process.exit(0)).catch(e=>{note('FAIL: '+e.message);process.exit(1);});
