'use strict';
const $=id=>document.getElementById(id);
let tools=[],category='All',active=null,selected=[];
const dialog=$('dialog');
function node(tag,text,cls){const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e;}
function render(){
  const q=$('search').value.toLowerCase().trim();
  const shown=tools.filter(t=>(category==='All'||t.category===category)&&[t.name,t.description,t.category].join(' ').toLowerCase().includes(q));
  $('count').textContent=shown.length+' tools';
  $('grid').replaceChildren(...shown.map(t=>{
    const button=node('button','','tool');button.type='button';
    button.append(node('span',t.name.split(' ').map(x=>x[0]).join('').slice(0,3).toUpperCase(),'glyph'),node('strong',t.name),node('p',t.description),node('small',t.category));
    button.onclick=()=>open(t);return button;
  }));
  $('filters').replaceChildren(...['All',...new Set(tools.map(t=>t.category))].map(c=>{
    const b=node('button',c,c===category?'active':'');b.onclick=()=>{category=c;render();};return b;
  }));
}
function showFiles(){ $('file-info').textContent=selected.length?selected.map(f=>f.name).join(' · '):'No files selected'; }
function open(t){
  active=t;selected=[];$('form').reset();$('tool-title').textContent=t.name;$('description').textContent=t.description;$('files').multiple=t.multiple;$('files').accept=t.accept;$('status').textContent='';showFiles();
  $('options').replaceChildren(...t.options.map(o=>{
    const label=node('label','','field');label.append(node('span',o.label));const input=document.createElement('input');input.name=o.key;input.value=o.initial;input.type=o.key==='password'?'password':'text';input.autocomplete='off';label.append(input);return label;
  }));dialog.showModal();
}
$('files').onchange=e=>{selected=[...e.target.files];showFiles();};
$('drop').ondragover=e=>e.preventDefault();
$('drop').ondrop=e=>{e.preventDefault();if(!active)return;const incoming=[...e.dataTransfer.files];if(!active.multiple&&incoming.length!==1){$('status').textContent='Choose one file.';return;}selected=incoming;const dt=new DataTransfer();selected.forEach(f=>dt.items.add(f));$('files').files=dt.files;showFiles();};
$('close').onclick=()=>{if(!$('submit').disabled)dialog.close();};
dialog.addEventListener('cancel',e=>{if($('submit').disabled)e.preventDefault();});
$('search').oninput=render;
$('form').onsubmit=async e=>{
  e.preventDefault();if(!active||!selected.length)return;const btn=$('submit');btn.disabled=true;$('status').textContent='Processing on your server…';
  try{
    const body=new FormData();selected.forEach(f=>body.append('files',f));const opts=Object.fromEntries([...$('options').querySelectorAll('input')].map(i=>[i.name,i.value]));body.append('options',JSON.stringify(opts));
    const r=await fetch('/api/tools/'+active.id,{method:'POST',body});
    if(!r.ok){const err=await r.json().catch(()=>({detail:'Request failed'}));throw new Error(typeof err.detail==='string'?err.detail:'Request failed');}
    const blob=await r.blob();const name=/filename="([^"]+)"/.exec(r.headers.get('Content-Disposition')||'')?.[1]||'result';const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);$('status').textContent='Done. Your download has started.';
  }catch(err){$('status').textContent=err.message;}finally{btn.disabled=false;}
};
fetch('/api/tools').then(r=>{if(!r.ok)throw Error('Failed to load tools');return r.json();}).then(data=>{tools=data;render();}).catch(e=>$('grid').textContent=e.message);
