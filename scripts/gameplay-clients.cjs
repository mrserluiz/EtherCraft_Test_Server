// No real Minecraft/Xbox accounts. Never connect beyond this loopback fixture.
const fs = require('node:fs');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { Vec3 } = require('vec3');
const [cwd, kind, report, diagnostics] = process.argv.slice(2);
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
let log = '';
let server;
const bots = [];
const note = message => {
  console.log(message);
  fs.appendFileSync(report, message + '\n');
};
const check = (condition, message) => {
  if (!condition) throw new Error(message);
};
async function until(fn, what, timeout=20000) {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    if (server?.exitCode != null) throw new Error('Paper exited early');
    if (fn()) return;
    await sleep(250);
  }
  throw new Error('Timeout: ' + what);
}
function cmd(s) {
  if (!server || server.exitCode !== null) throw new Error('Paper not running');
  server.stdin.write(s+'\n');
}
async function join(name) {
  const mineflayer = require('mineflayer');
  const bot = mineflayer.createBot({host:'127.0.0.1', port:25565, username:name, auth:'offline', version:'1.21.6', viewDistance:'tiny', hideErrors:true, physicsEnabled:false});
  bots.push(bot);
  bot.physicsEnabled = false;
  bot.messages = [];
  bot.on('messagestr', x => bot.messages.push(String(x)));
  bot.on('error', err => note('Client error ('+name+'): '+String(err.message).slice(0,200)));
  bot.on('kicked', x => note('Synthetic Java client kicked ('+name+'): '+JSON.stringify(x).slice(0,200)));
  let spawned = false;
  bot.once('spawn', () => { spawned = true; });
  await until(() => spawned, 'Java spawn for '+name, 45000);
  await until(() => bot.entity && bot.entity.position, 'Java position for '+name);
  note('PASS: Java offline bot spawned through fixture-only ViaBackwards: '+name);
  return bot;
}
async function tp(bot, x, y, z) {
  cmd('tp '+bot.username+' '+x+' '+y+' '+z);
  await until(() => bot.entity?.position?.distanceTo(new Vec3(x,y,z)) < 1.4, 'teleport '+bot.username);
  await sleep(900);
}
async function getBlock(bot,pos) {
  await until(() => bot.blockAt(pos) != null, 'block available '+pos);
  return bot.blockAt(pos);
}
async function equip(bot, name) {
  await until(() => bot.inventory.items().some(x=>x.name===name), name+' in '+bot.username+' inventory', 12000);
  const item = bot.inventory.items().find(x=>x.name===name);
  await bot.equip(item,'hand');
  await sleep(500);
  check(bot.heldItem?.name===name,'Equip failed '+name);
}
async function click(bot,pos) {
  const b = await getBlock(bot,pos);
  await bot.lookAt(pos.offset(.5,.5,.5),true);
  await bot.activateBlock(b, new Vec3(0,1,0));
}
function claimState() {
  const path = cwd+'/plugins/GriefPreventionData/ClaimData';
  if (!fs.existsSync(path)) return '';
  return fs.readdirSync(path).filter(f=>/^\d+(\.yml)?$/.test(f))
    .sort().map(f=>f+'\n'+fs.readFileSync(path+'/'+f,'utf8')).join('\n');
}
async function javaChecks() {
  const owner = await join('LabOwner');
  const visitor = await join('LabVisitor');
  // Build a completely synthetic arena via the console. Not an actual claim from production.
  cmd('fill -5 150 -5 20 150 20 minecraft:stone');
  cmd('fill -5 151 -5 20 157 20 minecraft:air');
  cmd('time set day');
  cmd('weather clear');
  cmd('gamemode survival LabOwner');
  cmd('gamemode survival LabVisitor');
  await sleep(1800);
  await tp(owner,1.5,151,1.5);
  await tp(visitor,8.5,151,8.5);
  cmd('give LabOwner minecraft:golden_shovel 1');
  cmd('give LabVisitor minecraft:golden_shovel 1');
  await equip(owner,'golden_shovel');
  await equip(visitor,'golden_shovel');
  let start=owner.messages.length;
  await click(owner,new Vec3(0,150,0));
  await sleep(700);
  await tp(owner,10.5,151,10.5);
  await click(owner,new Vec3(11,150,11));
  await until(()=>owner.messages.slice(start).some(m=>/Claim created/i.test(m)),'GP owner claim created',15000);
  await until(()=>claimState().length>0,'GP claim written to synthetic disk');
  let before = claimState();
  note('PASS: owner used golden shovel to create a claim; claim persisted');
  await tp(visitor,1.5,151,1.5);
  start=visitor.messages.length;
  await click(visitor,new Vec3(0,150,0));
  await until(()=>visitor.messages.slice(start).some(m=>/overlap|only .*modify|permission/i.test(m)),'GP denied visitor shovel at owner corner',12000);
  await tp(visitor,14.5,151,14.5);
  await click(visitor,new Vec3(15,150,15));
  await sleep(1200);
  check(claimState()===before,'Claim data was changed by visitor shovel');
  note('PASS: visitor denied at owner corner; original claim file unchanged');
  // Use an actually placed door, trapdoor, fence gate. Owner interaction is
  // the positive control and visitor receives GP access denial.
  cmd('give LabOwner minecraft:oak_door 1');
  cmd('give LabOwner minecraft:oak_trapdoor 1');
  cmd('give LabOwner minecraft:oak_fence_gate 1');
  await tp(owner,5.5,151,4.5);
  const items = [
    ['oak_door',new Vec3(6,150,6)],
    ['oak_trapdoor',new Vec3(7,150,6)],
    ['oak_fence_gate',new Vec3(8,150,6)]
  ];
  for (const [name, floor] of items) {
    await equip(owner,name);
    await owner.lookAt(floor.offset(.5,1,.5),true);
    await owner.placeBlock(await getBlock(owner,floor),new Vec3(0,1,0));
    const target=floor.offset(0,1,0);
    await until(()=>owner.blockAt(target)?.name===name, 'owner placed '+name);
    let initial=owner.blockAt(target).getProperties().open;
    check(typeof initial==='boolean','No open property for '+name);
    // Empty main hand for visible normal interaction.
    await owner.unequip('hand');
    await click(owner,target);
    await until(()=>owner.blockAt(target)?.getProperties().open===!initial,'owner toggled '+name,12000);
    note('PASS: owner toggled '+name);
    await tp(visitor,5.5,151,4.5);
    await visitor.unequip('hand');
    await until(()=>visitor.blockAt(target)?.getProperties().open===!initial,'visitor sees initial '+name);
    start=visitor.messages.length;
    await click(visitor,target);
    await until(()=>visitor.messages.slice(start).some(m=>/permission|claim/i.test(m)),'visitor denied '+name,12000);
    await sleep(1000);
    check(owner.blockAt(target)?.getProperties().open===!initial,'Visitor changed '+name);
    note('PASS: visitor was denied '+name+' and state did not change');
    // Owner closes the block; verifies denial did not leave it unusable.
    await click(owner,target);
    await until(()=>owner.blockAt(target)?.getProperties().open===initial,'owner restored '+name);
  }
}
async function bedrockChecks() {
  const bedrock = require('bedrock-protocol');
  // Query only the synthetic loopback socket. The library's ping helper
  // unconditionally loads a native binding; a raw standard ping avoids it.
  const dgram = require('node:dgram');
  const magic = Buffer.from('00ffff00fefefefefdfdfdfd12345678','hex');
  const pong = await new Promise((resolve,reject)=>{
    const socket=dgram.createSocket('udp4');
    const timer=setTimeout(()=>{socket.close();reject(new Error('No RakNet advertisement'));},10000);
    socket.on('error',e=>{clearTimeout(timer);socket.close();reject(e);});
    socket.on('message', packet=>{
      if(packet.length>=35 && packet[0]===0x1c && packet.subarray(17,33).equals(magic)){
        clearTimeout(timer); socket.close(); resolve(packet);
      }
    });
    const ping = Buffer.alloc(33);
    ping[0]=0x01;ping.writeBigUInt64BE(BigInt(Date.now()),1);magic.copy(ping,9);
    ping.writeBigUInt64BE(0x4c41424f46464c4en,25);
    socket.send(ping,19132,'127.0.0.1');
  });
  check(pong.readUInt16BE(33)>0, 'Empty RakNet advertisement');
  note('PASS: Geyser answered a local Bedrock RakNet advertisement (not NetherNet login)');
  const client = bedrock.createClient({host:'127.0.0.1',port:19132,username:'LabBedrock',offline:true,skipPing:true,version:'1.26.70',transport:'raknet',raknetBackend:'jsp-raknet',followPort:false,useRaknetWorkers:false});
  bots.push(client);
  let start=false,spawned=false,closed=false;
  client.on('start_game',()=>{start=true;});
  client.on('spawn',()=>{spawned=true;});
  client.on('error',e=>note('Bedrock synthetic client error: '+String(e.message).slice(0,200)));
  client.on('close',()=>{closed=true;});
  await until(()=>start || closed, 'Bedrock start_game through Geyser',60000);
  check(start,'Bedrock closed before start_game');
  note('PASS: offline Bedrock protocol start_game via Geyser (not Floodgate/Xbox authentication)');
  await until(()=>spawned || closed, 'Bedrock spawn',30000);
  check(spawned,'Bedrock closed before spawn');
  note('PASS: offline Bedrock protocol spawn via Geyser; gameplay and real mobile/console remain untested');
}
async function main(){
  server = spawn('java',['-Xms512M','-Xmx3G','-jar','paper.jar','--nogui'],{cwd,stdio:['pipe','pipe','pipe']});
  const add = d => { log += d.toString(); if (log.length > 4_000_000) log = log.slice(-4_000_000); };
  server.stdout.on('data',add);server.stderr.on('data',add);
  server.on('error', e=>note('Server spawn error: '+String(e.message).slice(0,200)));
  try {
    await until(()=>/Done \([\d.,]+s\)! For help/.test(log), 'Paper startup',300000);
    check(/server-ip=127\.0\.0\.1/.test(fs.readFileSync(cwd+'/server.properties','utf8')), 'Loopback binding not confirmed');
    await sleep(8000);
    if(kind === 'java') await javaChecks();
    else if(kind === 'bedrock') await bedrockChecks();
    else throw new Error('Unknown fixture');
    note('PASS: synthetic '+kind+' gameplay fixture');
  } finally {
    for(const bot of bots){
      try { if (typeof bot.quit==='function') bot.quit(); else if(typeof bot.close==='function') bot.close(); } catch {}
    }
    if(server?.exitCode===null) {
      cmd('stop');
      await Promise.race([once(server,'exit'),sleep(25000)]);
      if(server.exitCode===null) server.kill('SIGKILL');
    }
    const lines=log.split('\n').filter(l=>/\b(?:ERROR|WARN|FATAL)\]:|Exception|Enabling |Disabling |Done \(|LabOwner|LabVisitor|LabBedrock/.test(l)&&!/password|token|credential|secret|private.key|authorization|api.key|bearer|device.code/i.test(l));
    fs.writeFileSync(diagnostics,lines.slice(-260).join('\n')+'\n');
  }
}
main().then(()=>process.exit(0)).catch(e=>{note('FAIL: '+String(e.message).slice(0,250));process.exit(1);});
