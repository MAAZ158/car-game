// Sends a .py file to the BlenderMCP add-on (127.0.0.1:9876) in a running Blender and prints the result.
// node bl.js file.py  |  node bl.js --type get_scene_info
const net=require('net'),fs=require('fs');const a=process.argv.slice(2);
const cmd=a[0]==='--type'?{type:a[1],params:{}}:{type:'execute_code',params:{code:fs.readFileSync(a[0],'utf8')}};
const s=net.connect(9876,'127.0.0.1',()=>s.write(JSON.stringify(cmd)));let buf='';
s.setTimeout(600000,()=>{console.log('TIMEOUT');s.destroy()});
s.on('data',d=>{buf+=d;try{const r=JSON.parse(buf);s.end();
 if(r.status!=='success'){let m=r.message;try{const j=JSON.parse(m);m=j.traceback||j.message}catch{};console.log('ERROR\n'+m);process.exitCode=1}
 else console.log(typeof r.result==='object'?(r.result.result??JSON.stringify(r.result)):r.result)}catch{}});
s.on('error',e=>{console.log('CONNECT',e.message);process.exitCode=2});
