'use strict';
const $ = id => document.getElementById(id);
const modes = {
  allocation: ['Memory allocation','Explore placement policies, compaction and external fragmentation.'],
  paging: ['Virtual memory','Inspect page replacement, locality, page faults and dirty writebacks.'],
  gc: ['Garbage collection','Follow object reachability, reclamation and promotion.'],
  history: ['Experiment history','Open or remove experiments stored in your local session.']
};
const policies = {
  allocation: [['first','First fit'],['best','Best fit'],['worst','Worst fit'],['next','Next fit']],
  paging: [['fifo','FIFO'],['lru','Least recently used'],['optimal','Optimal (offline)'],['clock','Clock']],
  gc: [['sweep','Mark and sweep'],['compact','Mark and compact'],['generational','Generational']]
};
let mode = 'allocation', result = null, index = 0, timer = null, busy = false;
const pretty = s => s.replaceAll('_',' ').replace(/^./,c=>c.toUpperCase());
function element(tag,text) {
  const el=document.createElement(tag);
  if(text!==undefined) el.textContent=text;
  return el;
}
function status(message,error=false) {
  $('status').textContent=message;
  $('status').classList.toggle('error',error);
}
function field(name,label,value,min,max) {
  const l=element('label',label), input=element('input');
  Object.assign(input,{name,type:'number',value,min,max,required:true});
  l.append(input); $('fields').append(l);
}
function selection(name,label,choices,value) {
  const l=element('label',label), select=element('select');
  select.name=name;
  for(const [key,text] of choices){const opt=element('option',text);opt.value=key;select.append(opt);}
  select.value=value; l.append(select); $('fields').append(l);
}
function buildForm(c={}) {
  $('fields').replaceChildren();
  selection('strategy','Algorithm',policies[mode],c.strategy??policies[mode][0][0]);
  field('seed','Random seed',c.seed??7,0,4294967295);
  field('steps','Simulation steps',c.steps??60,1,200);
  if(mode==='paging'){
    field('frames','Physical frames',c.frames??4,1,24);
    field('pages','Virtual pages',c.pages??12,1,64);
    field('locality','Locality (%)',c.locality??80,0,100);
    field('write','Write probability (%)',c.write??20,0,100);
    selection('pattern','Reference pattern',[['local','Locality'],['scan','Sequential scan'],['random','Random']],c.pattern??'local');
    const l=element('label','Custom page trace (optional)'),ta=element('textarea');
    ta.name='trace';ta.placeholder='0, 1, 2, 0, 3, 1';ta.value=(c.trace??[]).join(', ');
    l.append(ta);$('fields').append(l);
  } else {
    field('capacity','Memory capacity (units)',c.capacity??128,8,512);
    field('max_size','Maximum request size',c.max_size??(mode==='gc'?12:24),1,mode==='gc'?128:512);
    field('release','Release probability (%)',c.release??(mode==='gc'?40:35),0,100);
    if(mode==='allocation') selection('compact','Compaction on failure',[['false','Disabled'],['true','Enabled']],String(c.compact??false));
    else {
      field('interval','GC interval (steps)',c.interval??8,1,50);
      field('major_every','Full GC cadence',c.major_every??3,1,10);
    }
  }
}
function readConfig() {
  if(!$('config').reportValidity()) throw Error('Check configuration values.');
  const c={mode};
  for(const [key,value] of new FormData($('config'))){
    if(key==='trace'){
      const tokens=value.trim()?value.trim().split(/[\s,]+/):[];
      if(tokens.some(t=>!/^\d+$/.test(t))) throw Error('Trace must contain nonnegative integer pages.');
      c[key]=tokens.map(Number);
    } else if(key==='compact') c[key]=value==='true';
    else if(['strategy','pattern'].includes(key)) c[key]=value;
    else c[key]=Number(value);
  }
  return c;
}
function stop(){
  clearInterval(timer);timer=null;$('play').textContent='Play';
}
function switchMode(next,c={}){
  if(busy)return;
  stop();
  mode=next;result=null;index=0;
  for(const b of document.querySelectorAll('.nav')) {
    b.classList.toggle('active',b.dataset.mode===mode);
    b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
  }
  $('heading').textContent=modes[mode][0];$('description').textContent=modes[mode][1];
  $('workspace').hidden=mode==='history';$('history').hidden=mode!=='history';
  $('comparison').hidden=true;
  status('Ready.');
  if(mode==='history'){loadHistory();return;}
  buildForm(c);render();
}
async function api(path,method='GET',body){
  const options={method};
  if(body!==undefined){options.headers={'Content-Type':'application/json'};options.body=JSON.stringify(body);}
  const response=await fetch(path,options);
  const data=await response.json();
  if(!response.ok)throw Error(data.error??'Request failed.');
  return data;
}
function setBusy(value){
  busy=value;
  for(const b of document.querySelectorAll('#config button,.nav'))b.disabled=value;
}
async function run(compare=false){
  if(busy)return;
  try{
    const c=readConfig();setBusy(true);stop();status(compare?'Comparing algorithms…':'Running simulation…');
    const data=await api(compare?'/api/compare':'/api/run','POST',c);
    if(compare){table($('compareTable'),['strategy',...Object.keys(data[0].summary)],data.map(r=>({strategy:r.strategy,...r.summary})));$('comparison').hidden=false;}
    else{result=data;index=0;$('comparison').hidden=true;render();}
    status(compare?'Comparison complete.':'Simulation saved to experiment history.');
  }catch(e){status(e.message,true);}
  finally{setBusy(false);}
}
function table(target,keys,rows){
  const head=element('thead'),tr=element('tr');
  keys.forEach(k=>tr.append(element('th',pretty(k))));
  head.append(tr);
  const body=element('tbody');
  rows.forEach(row=>{
    const r=element('tr');keys.forEach(k=>r.append(element('td',row[k]===null?'—':String(row[k]??'—'))));
    if(row.step===index+1&&target===$('events'))r.classList.add('selected');
    if(target===$('events'))r.addEventListener('click',()=>{index=row.step-1;render();});
    body.append(r);
  });target.replaceChildren(head,body);
}
function canvas(id){
  const el=$(id),ctx=el.getContext('2d');
  ctx.clearRect(0,0,el.width,el.height);ctx.font='15px system-ui';
  return [el,ctx];
}
const palette=['#3679da','#1c9c84','#a15dcc','#d28d25','#6879c5','#d45b7a','#2199b9'];
function memory(event){
  const [el,ctx]=canvas('memory');
  if(!event){ctx.fillStyle='#8494aa';ctx.fillText('Run a simulation to view memory.',24,86);return;}
  if(mode==='paging'){
    const cols=Math.min(12,event.frames.length),w=(el.width-36)/cols,h=66;
    event.frames.forEach((b,i)=>{
      const x=18+(i%cols)*w,y=15+Math.floor(i/cols)*80;
      ctx.fillStyle=b?palette[b.page%palette.length]:'#dde5ef';ctx.fillRect(x+2,y,w-4,h);
      ctx.fillStyle=b?'#fff':'#53677c';ctx.font='13px system-ui';
      ctx.fillText('F'+i,x+8,y+20);
      ctx.font='bold 18px system-ui';ctx.fillText(b?'P'+b.page:'—',x+8,y+45);
      if(b?.dirty){ctx.font='11px system-ui';ctx.fillText('*',x+w-14,y+18);}
    });
    $('legend').textContent='F = physical frame · P = virtual page · * = dirty page';
    $('details').textContent=event.victim===null?'No page evicted.':'Evicted P'+event.victim+(event.dirty_victim?' (dirty writeback)':'');
    return;
  }
  const cap=result.config.capacity,x0=18,w=el.width-36,scale=w/cap;
  ctx.fillStyle='#dfe7f1';ctx.fillRect(x0,48,w,76);
  for(const b of event.blocks){
    const x=x0+b.start*scale,bw=b.size*scale;
    ctx.fillStyle=mode==='gc'?(b.reachable?palette[b.id%palette.length]:'#aeb6c3'):palette[b.id%palette.length];
    ctx.fillRect(x,48,Math.max(1,bw-1),76);
    if(bw>36){ctx.fillStyle='white';ctx.font='bold 14px system-ui';ctx.fillText((mode==='gc'?'O':'A')+b.id,x+4,77);ctx.font='12px system-ui';ctx.fillText(b.size+'u',x+4,98);}
  }
  ctx.fillStyle='#607189';ctx.font='13px system-ui';
  for(let i=0;i<=4;i++){const x=x0+w*i/4;ctx.fillRect(x,126,1,7);let v=String(Math.round(cap*i/4));ctx.fillText(v,Math.min(x,el.width-33),150);}
  $('legend').textContent=mode==='gc'?'Colored: reachable objects · Gray: unreachable objects or free space':'Colored: allocated blocks · Light gray: free memory';
  $('details').textContent=mode==='gc'?event.blocks.map(b=>'O'+b.id+' @ '+b.start+' · '+b.size+'u · age '+b.age+(b.root?' · root':'')+' · refs: '+(b.refs.join(', ')||'none')).join('\n'):event.blocks.map(b=>'A'+b.id+' @ '+b.start+' · '+b.size+' units').join('   |   ');
}
function chart(){
  const [el,ctx]=canvas('chart');
  if(!result){ctx.fillStyle='#8494aa';ctx.fillText('No performance data yet.',24,110);return;}
  const keys=mode==='paging'?['hits','faults']:['used','free'];
  const max=mode==='paging'?result.events.length:result.config.capacity;
  const x=45,y=20,w=el.width-65,h=el.height-56;
  ctx.font='12px system-ui';ctx.strokeStyle='#dce5ef';ctx.fillStyle='#607189';
  for(let i=0;i<=4;i++){const yy=y+h*i/4;ctx.beginPath();ctx.moveTo(x,yy);ctx.lineTo(x+w,yy);ctx.stroke();ctx.fillText(String(Math.round(max*(4-i)/4)),6,yy+4);}
  keys.forEach((k,i)=>{
    ctx.strokeStyle=palette[i];ctx.lineWidth=3;ctx.beginPath();
    result.events.forEach((e,j)=>{const xx=x+w*j/Math.max(1,result.events.length-1),yy=y+h*(1-e[k]/max);if(j===0)ctx.moveTo(xx,yy);else ctx.lineTo(xx,yy);});ctx.stroke();
    ctx.fillStyle=palette[i];ctx.fillText(pretty(k),x+i*125,el.height-6);
  });
  ctx.lineWidth=1;ctx.strokeStyle='#637487';const xx=x+w*index/Math.max(1,result.events.length-1);
  ctx.beginPath();ctx.moveTo(xx,y);ctx.lineTo(xx,y+h);ctx.stroke();
}
function render(){
  const keys=mode==='paging'?['hits','faults','hit_rate','evictions','writebacks']:mode==='gc'?['allocated','failed','collections','reclaimed','promoted','fragmentation']:['allocated','released','failed','used','fragmentation','compactions'];
  $('metrics').replaceChildren(...keys.map(k=>{const box=element('div');box.className='metric';box.append(element('span',pretty(k)),element('strong',result?String(result.summary[k])+(['hit_rate','fragmentation'].includes(k)?'%':''):'—'));return box;}));
  $('visualTitle').textContent=mode==='paging'?'Physical frame map':mode==='gc'?'Object heap':'Memory layout';
  for(const id of ['play','prev','next','step','json','csv'])$(id).disabled=!result;
  const e=result?.events[index];
  $('stepLabel').textContent=e?'Step '+(index+1)+' / '+result.events.length:'No run';
  $('stepAction').textContent=e?.action??'Run an experiment to inspect its state.';
  $('step').max=result?.events.length??1;$('step').value=index+1;
  $('legend').textContent='';$('details').textContent='';
  memory(e);chart();
  table($('events'),mode==='paging'?['step','action','hits','faults','victim']:mode==='gc'?['step','action','used','free','garbage','reclaimed']:['step','action','used','free','largest_hole','fragmentation'],result?.events??[]);
}
function move(delta){if(result){index=Math.min(result.events.length-1,Math.max(0,index+delta));render();}}
function download(format){
  if(!result)return;
  let body;
  if(format==='json')body=JSON.stringify(result,null,2);
  else {
    const keys=mode==='paging'?['step','action','page','hit','victim','hits','faults']:['step','action','used','free','fragmentation'];
    body=[keys.join(','),...result.events.map(e=>keys.map(k=>'"'+String(e[k]??'').replaceAll('"','""')+'"').join(','))].join('\r\n');
  }
  const url=URL.createObjectURL(new Blob([body],{type:format==='json'?'application/json':'text/csv'}));
  const a=element('a');a.href=url;a.download='memlab-'+mode+'.'+format;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
async function loadHistory(){
  try {
    const rows=await api('/api/history');
    if(mode!=='history')return;
    $('historyList').replaceChildren();
    if(!rows.length)$('historyList').append(element('p','No saved experiments yet.'));
    for(const row of rows){
      const line=element('div');line.className='historyrow';
      const left=element('div');left.append(element('strong','Experiment #'+row.id),element('p',row.created+' UTC'));
      const right=element('div'),open=element('button','Open'),remove=element('button','Delete');
      open.onclick=async()=>{try{const r=await api('/api/history/'+row.id);if(mode!=='history')return;switchMode(r.config.mode,r.config);result=r;render();status('Saved experiment loaded.');}catch(e){status(e.message,true);}};
      remove.onclick=async()=>{if(!confirm('Delete this experiment?'))return;try{await api('/api/history/'+row.id,'DELETE');loadHistory();}catch(e){status(e.message,true);}};
      right.append(open,remove);line.append(left,right);$('historyList').append(line);
    }
  }catch(e){status(e.message,true);}
}
document.querySelectorAll('.nav').forEach(b=>b.onclick=()=>switchMode(b.dataset.mode));
$('config').onsubmit=e=>{e.preventDefault();run();};
$('compare').onclick=()=>run(true);
$('preset').onclick=()=>{buildForm(mode==='paging'?{strategy:'lru',frames:3,pages:8,trace:[7,0,1,2,0,3,0,4,2,3,0,3,2]}:mode==='gc'?{strategy:'generational',capacity:64,interval:5,release:65,max_size:8}:{strategy:'best',capacity:72,max_size:18,compact:true,release:45});status('Example loaded. Run to inspect.');};
$('step').oninput=()=>{stop();index=Number($('step').value)-1;render();};
$('prev').onclick=()=>{stop();move(-1);};$('next').onclick=()=>{stop();move(1);};
$('play').onclick=()=>{if(timer){stop();return;}if(!result)return;if(index===result.events.length-1){index=0;render();} $('play').textContent='Pause';timer=setInterval(()=>{move(1);if(index===result.events.length-1)stop();},500);};
$('json').onclick=()=>download('json');$('csv').onclick=()=>download('csv');$('refresh').onclick=loadHistory;
switchMode('allocation');
