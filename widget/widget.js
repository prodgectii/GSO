/* GSO assistant. Embed: <script src="http://localhost:8000/widget.js" data-api="http://localhost:8000"></script> */
(() => {
  if (window.__gsoAssistantLoaded) return;
  window.__gsoAssistantLoaded = true;
  const script = document.currentScript;
  const api = (script?.dataset.api || new URL(script.src).origin).replace(/\/$/, '');
  const host = document.createElement('div');
  host.id = 'gso-ai-assistant-host';
  document.body.appendChild(host);
  const root = host.attachShadow({mode: 'open'});
  const style = document.createElement('style');
  style.textContent = `
    *{box-sizing:border-box}button,input{font:inherit} .toggle{position:fixed;right:20px;bottom:20px;z-index:2147483646;border:0;border-radius:30px;background:#6248d8;color:white;padding:13px 20px;box-shadow:0 8px 30px #0003;cursor:pointer;font-weight:700}
    .panel{position:fixed;right:20px;bottom:78px;z-index:2147483646;width:min(410px,calc(100vw - 24px));height:min(590px,calc(100vh - 105px));background:#fff;color:#1d2433;border:1px solid #d8deea;border-radius:17px;box-shadow:0 14px 45px #0003;display:flex;flex-direction:column;overflow:hidden;font:14px system-ui,sans-serif}
    .panel[hidden]{display:none}.header{padding:15px 18px;background:#f2f0ff;display:flex;align-items:center;justify-content:space-between;font-weight:700}.close{border:0;background:transparent;font-size:22px;cursor:pointer}
    .messages{flex:1;overflow-y:auto;padding:15px;display:flex;flex-direction:column;gap:12px}.bubble{max-width:94%;padding:11px 13px;border-radius:12px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45}.user{align-self:flex-end;background:#e7e2ff}.assistant{align-self:flex-start;background:#f2f4f8}
    details{margin-top:8px}pre{overflow:auto;white-space:pre-wrap;background:#1f2937;color:#e5e7eb;padding:10px;border-radius:7px;font-size:12px}.table-wrap{overflow:auto;max-height:210px;margin-top:10px}table{border-collapse:collapse;font-size:12px}th,td{border:1px solid #cdd5e0;padding:6px;text-align:left;white-space:nowrap}
    .form{display:flex;gap:8px;border-top:1px solid #ddd;padding:12px}.input{flex:1;min-width:0;border:1px solid #c7cfdd;border-radius:9px;padding:10px}.send{border:0;border-radius:9px;background:#6248d8;color:white;padding:10px 13px;cursor:pointer}.send:disabled{opacity:.5}.muted{color:#6b7280;font-size:12px}
  `;
  root.appendChild(style);
  const toggle = document.createElement('button'); toggle.className='toggle'; toggle.textContent='✦ Ассистент'; toggle.setAttribute('aria-label','Открыть ИИ-ассистента');
  const panel = document.createElement('section'); panel.className='panel'; panel.hidden=true; panel.setAttribute('aria-label','Чат ИИ-ассистента');
  const header=document.createElement('div');header.className='header';header.textContent='ИИ-ассистент ГСО';
  const close=document.createElement('button');close.className='close';close.textContent='×';close.setAttribute('aria-label','Закрыть чат');header.appendChild(close);
  const messages=document.createElement('div');messages.className='messages';messages.setAttribute('role','log');messages.setAttribute('aria-live','polite');
  const form=document.createElement('form');form.className='form';
  const input=document.createElement('input');input.className='input';input.placeholder='Спросите об объектах…';input.required=true;input.maxLength=1000;input.setAttribute('aria-label','Ваш вопрос');
  const send=document.createElement('button');send.className='send';send.type='submit';send.textContent='Отправить';form.append(input,send);
  panel.append(header,messages,form);root.append(toggle,panel);
  const chat_history = [];
  const addMessage=(text,who)=>{const el=document.createElement('div');el.className='bubble '+who;el.textContent=text;messages.appendChild(el);messages.scrollTop=messages.scrollHeight;return el;};
  addMessage('Привет! Спросите о сроках, финансировании, статусах и муниципалитетах.', 'assistant');
  toggle.onclick=()=>{panel.hidden=!panel.hidden;if(!panel.hidden)input.focus();};close.onclick=()=>{panel.hidden=true;};
  form.addEventListener('submit',async e=>{
    e.preventDefault();const question=input.value.trim();if(!question)return;
    addMessage(question,'user');
    chat_history.push({role: 'user', content: question});
    input.value='';input.disabled=true;send.disabled=true;
    const loading=addMessage('Анализирую данные…','assistant');
    try{
      const response=await fetch(api+'/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question, chat_history})});
      const data=await response.json();
      if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:'Ошибка API');
      loading.textContent=data.answer;
      chat_history.push({role: 'assistant', content: data.answer + '\nSQL: ' + data.sql});
      const details=document.createElement('details');const summary=document.createElement('summary');summary.textContent='Показать SQL';
      const pre=document.createElement('pre');pre.textContent=data.sql;details.append(summary,pre);loading.appendChild(details);
      if(data.rows?.length){const wrap=document.createElement('div');wrap.className='table-wrap';const table=document.createElement('table');const tr=document.createElement('tr');
        data.columns.forEach(c=>{const th=document.createElement('th');th.textContent=c;tr.appendChild(th);});table.appendChild(tr);
        data.rows.forEach(row=>{const tr=document.createElement('tr');data.columns.forEach(c=>{const td=document.createElement('td');td.textContent=row[c]??'—';tr.appendChild(td);});table.appendChild(tr);});wrap.appendChild(table);loading.appendChild(wrap);}
      if(data.truncated){const note=document.createElement('div');note.className='muted';note.textContent=`Показано ${data.rows.length} строк. Результат ограничен.`;loading.appendChild(note);}
    }catch(err){loading.textContent='Ошибка: '+err.message;}
    finally{input.disabled=false;send.disabled=false;input.focus();messages.scrollTop=messages.scrollHeight;}
  });
})();
