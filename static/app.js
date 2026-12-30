const $ = id => document.getElementById(id);
let reports = [], draft = {}, step = 'kind', lang = 'en', listening = false, recognition;
const phrases = {
  en: {
    start:'Hi! Did you lose something or find something?', item:'What item was it?', description:'Can you describe it? Include its color or distinguishing features.', location:'Where was it last seen or found?', date:'When did this happen?', confirm:'Here is your report. Save it?', saved:'Report saved. Would you like to check for possible matches?', retry:'I couldn’t save the report. Please try again.', kind:'Please choose Lost or Found.', yes:'Yes', no:'Start over', check:'Check matches', fresh:'New report'
  },
  hi: {
    start:'नमस्ते! आपकी कोई चीज़ खोई है या आपको कुछ मिला है?', item:'कौन सी चीज़ थी?', description:'उसका रंग और पहचान बताइए।', location:'वह कहाँ खोई या मिली?', date:'यह कब हुआ?', confirm:'यह आपकी रिपोर्ट है। सेव करें?', saved:'रिपोर्ट सेव हो गई। क्या मिलती-जुलती रिपोर्ट देखना चाहेंगे?', retry:'रिपोर्ट सेव नहीं हुई। फिर कोशिश करें।', kind:'खोया या मिला चुनें।', yes:'हाँ', no:'फिर शुरू करें', check:'मिलान देखें', fresh:'नई रिपोर्ट'
  },
  hing: {
    start:'Hi! Aapka kuch lost hua hai ya aapko kuch mila hai?', item:'Kaunsi item thi?', description:'Uska color aur koi pehchaan bataiye.', location:'Kahan lost ya found hua?', date:'Kab hua tha?', confirm:'Yeh aapki report hai. Save karein?', saved:'Report save ho gayi. Possible matches dekhna chahenge?', retry:'Report save nahi hui. Phir try karein.', kind:'Lost ya Found choose karein.', yes:'Haan', no:'Phir shuru karein', check:'Matches dekhein', fresh:'Nayi report'
  }
};
function p(key){return phrases[lang][key]}
function detect(value){
  if(/[\u0900-\u097f]/.test(value)) return 'hi';
  if(/\b(mujhe|mera|meri|mere|kahan|kahaan|kal|aaj|mil[ai]|khoy[ai]|hua|thi|hai|haan|nahi|wala|ke paas)\b/i.test(value)) return 'hing';
  return lang;
}
function bubble(message, type=''){
  const el=document.createElement('div'); el.className='bubble '+type; el.textContent=message;
  $('messages').append(el); $('messages').scrollTop=$('messages').scrollHeight;
  if(!type && $('voice-out').checked && 'speechSynthesis' in window){
    speechSynthesis.cancel(); const utter=new SpeechSynthesisUtterance(message);
    utter.lang=lang==='hi'?'hi-IN':'en-IN'; speechSynthesis.speak(utter);
  }
}
function choices(options){
  const row=document.createElement('div'); row.className='choices';
  options.forEach(([label,action])=>{
    const b=document.createElement('button'); b.className='choice'; b.textContent=label;
    b.onclick=()=>{row.remove(); action()}; row.append(b);
  });
  $('messages').append(row); $('messages').scrollTop=$('messages').scrollHeight;
}
function reset(){
  draft={}; step='kind'; lang=$('language').value==='hi-IN'?'hi':'en';
  $('messages').replaceChildren(); bubble(p('start'));
  const labels=lang==='hi'?['मेरी चीज़ खो गई','मुझे कुछ मिला']:['I lost something','I found something'];
  choices([[labels[0],()=>submit(lang==='hi'?'खोया':'Lost')],[labels[1],()=>submit(lang==='hi'?'मिला':'Found')]]);
}
function askNext(){
  for(const field of ['item','description','location','date']){
    if(!draft[field]){step=field; bubble(p(field)); return}
  }
  step='confirm';
  bubble(p('confirm')+'\n'+draft.kind.toUpperCase()+' · '+draft.item+'\n'+draft.description+'\n'+draft.location+' · '+draft.date);
  choices([[p('yes'),()=>submit('yes')],[p('no'),()=>{bubble(p('no'),'user');reset()}]]);
}
async function submit(raw){
  const value=raw.trim(); if(!value || step==='saving') return;
  lang=detect(value);
  document.querySelectorAll('.choices').forEach(el=>el.remove());
  bubble(value,'user');
  if(step==='kind'){
    const lost=/\b(lost|lose|khoya|khoyi|gaya|gayi)\b|खोया|खोई|खो गया|खो गई|खो दिया/i.test(value);
    const found=/\b(found|find|mila|mili|paya|payi)\b|मिला|मिली|पाया/i.test(value);
    if(lost===found){bubble(p('kind'));return}
    draft.kind=lost?'lost':'found';
    const english=value.match(/\b(?:lost|found)\s+(?:(?:my|a|an|the)\s+)?(.+)/i);
    if(english) draft.item=english[1].replace(/[.!?]+$/,'');
    askNext(); return;
  }
  if(['item','description','location','date'].includes(step)){
    draft[step]=value; askNext(); return;
  }
  if(step==='confirm'){
    if(/^(no|start over|nahi|नहीं)$/i.test(value)){reset();return}
    if(!/^(yes|save|ok|okay|haan|ha|हाँ|हां|सेव करें)$/i.test(value)){bubble(p('confirm'));return}
    step='saving';
    try{
      const res=await fetch('/api/reports',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(draft)});
      if(!res.ok) throw new Error('save');
      const saved=await res.json(); step='done';
      bubble('✓ '+p('saved'),'action'); await refresh();
      choices([[p('check'),()=>{navigate('matches');$('match-select').value=saved.id; showMatches(saved.id)}],[p('fresh'),reset]]);
    }catch(e){step='confirm';bubble(p('retry'))}
    return;
  }
  if(step==='done'){reset()}
}
function navigate(page){
  document.querySelectorAll('.page').forEach(el=>el.hidden=el.id!==page+'-page');
  document.querySelectorAll('.nav').forEach(el=>el.classList.toggle('active',el.dataset.page===page));
  $('crumb').textContent={assistant:'Voice assistant',reports:'Reports',matches:'Find matches'}[page];
}
function reportCard(r, selectable=false){
  const el=document.createElement('article'); el.className='report';
  const tag=document.createElement('span'); tag.className='tag '+r.kind; tag.textContent=r.kind+' · #'+r.id;
  const title=document.createElement('h3'); title.textContent=r.item;
  const desc=document.createElement('p'); desc.textContent=r.description;
  const meta=document.createElement('p'); meta.textContent=r.location+' · '+r.date;
  el.append(tag,title,desc,meta);
  if(selectable){const b=document.createElement('button');b.className='subtle';b.textContent='Find matches';b.onclick=()=>{navigate('matches');$('match-select').value=r.id;showMatches(r.id)};el.append(b)}
  return el;
}
function renderReports(){
  const query=$('search').value.toLowerCase(), kind=$('kind-filter').value;
  const list=reports.filter(r=>(kind==='all'||r.kind===kind)&&[r.item,r.description,r.location,r.date].join(' ').toLowerCase().includes(query));
  $('report-list').replaceChildren(...list.map(r=>reportCard(r,true)));
  if(!list.length) $('report-list').textContent='No reports to show yet.';
}
async function refresh(){
  try{
    const res=await fetch('/api/reports'); if(!res.ok) throw new Error('load');
    reports=await res.json();
    $('lost-count').textContent=reports.filter(r=>r.kind==='lost').length;
    $('found-count').textContent=reports.filter(r=>r.kind==='found').length;
    renderReports();
    const selected=$('match-select').value;
    $('match-select').replaceChildren(...reports.map(r=>{const o=document.createElement('option');o.value=r.id;o.textContent='#'+r.id+' · '+r.kind+' · '+r.item;return o}));
    if(reports.some(r=>String(r.id)===selected)) $('match-select').value=selected;
    $('match-button').disabled=!reports.length;
  }catch(e){$('voice-status').textContent='Could not load reports. Check the local server and refresh.'}
}
async function showMatches(id){
  if(!id){$('match-list').textContent='Create a report first.';return}
  try{
    const res=await fetch('/api/matches/'+id);if(!res.ok) throw new Error('matches');
    const list=await res.json();$('match-list').replaceChildren(...list.map(r=>reportCard(r)));
    if(!list.length) $('match-list').textContent='No possible matches yet.';
  }catch(e){$('match-list').textContent='Could not load matches. Try again.'}
}
$('send').onclick=()=>{const v=$('message').value;$('message').value='';submit(v)};
$('message').addEventListener('keydown',e=>{if(e.key==='Enter') $('send').click()});
$('reset').onclick=reset;
document.querySelectorAll('.nav').forEach(b=>b.onclick=()=>navigate(b.dataset.page));
$('search').oninput=renderReports;$('kind-filter').onchange=renderReports;$('refresh').onclick=refresh;
$('match-button').onclick=()=>showMatches($('match-select').value);
$('language').onchange=()=>{lang=$('language').value==='hi-IN'?'hi':'en';if(step==='kind') reset()};
const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!SpeechRecognition){
  $('mic').disabled=true;$('voice-status').textContent='Speech recognition is unavailable in this browser. Please type your replies.';
}else{
  recognition=new SpeechRecognition(); recognition.interimResults=false; recognition.continuous=false;
  recognition.onstart=()=>{listening=true;$('mic').classList.add('listening');$('mic').textContent='■ Stop listening';$('voice-status').textContent='Listening…'};
  recognition.onresult=e=>{const value=e.results[0][0].transcript;$('message').value=value;};
  recognition.onerror=e=>{$('voice-status').textContent='Voice input unavailable ('+e.error+'). You can type instead.'};
  recognition.onend=()=>{listening=false;$('mic').classList.remove('listening');$('mic').textContent='◉  Start speaking';};
  $('mic').onclick=()=>{
    if(listening){recognition.stop();return}
    if('speechSynthesis' in window) speechSynthesis.cancel();
    recognition.lang=$('language').value;
    try{recognition.start();$('voice-status').textContent='Starting microphone…'}catch(e){$('voice-status').textContent='Could not start microphone. Try again.'}
  };
}
reset();refresh();
