'use strict';
const $=s=>document.querySelector(s);
const {rows,intro}=JSON.parse($('#dataset').textContent);
const labels={home:'快速上手',flows:'工作流',prompts:'提示词库',sop:'操作规程',decisions:'决策索引',learn:'工程入门',files:'交付资料'};
const icon=name=>'<svg class="i" aria-hidden="true"><use href="#'+name+'"/></svg>';
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const reader=$('#reader'), search=$('#searchDialog'), input=$('#global');
const to=(key,r)=>'#'+key+'/'+r.id;
const index=[];
for(const [key,list] of Object.entries(rows)){
  for(const r of list){
    const temp=document.createElement('div');
    temp.innerHTML=r.body||r.related||'';
    index.push({key,r,text:[r.id,r.title,r.cat||'',temp.textContent].join(' ').toLowerCase()});
  }
}
$('nav').innerHTML=Object.entries(labels).map(([k,title])=>'<a href="#'+k+'">'+icon(k)+title+
  (rows[k]?'<small>'+rows[k].length+'</small>':'')+'</a>').join('');
function row(key,r,global=false){
  return '<a href="'+to(key,r)+'" class="row"><b>'+r.id+'</b><span>'+esc(r.title)+'</span>'+
    (global?'<small>'+labels[key]+'</small>':icon('right'))+'</a>';
}
function listPage(key){
  const list=rows[key], categories=[...new Set(list.map(r=>r.cat).filter(Boolean))];
  reader.innerHTML='<div class="page-head"><h1>'+labels[key]+'</h1></div><div class="intro">'+(intro[key]||'')+'</div>'+
    (categories.length?'<div class="tools"><input type="search" aria-label="筛选条目" placeholder="输入编号或关键词"><select aria-label="选择主题"><option value="">全部主题</option>'+
      categories.map(cat=>'<option>'+esc(cat)+'</option>').join('')+'</select></div>':'')+'<div id="list"></div>';
  function filter(){
    const query=($('.tools input')?.value||'').trim().toLowerCase();
    const cat=$('.tools select')?.value||'';
    const entries=index.filter(e=>e.key===key&&(!cat||cat===e.r.cat)&&e.text.includes(query));
    let last='',html='';
    for(const {r} of entries){
      if(r.cat&&r.cat!==last){html+='<h2 class="group">'+esc(r.cat)+'</h2>';last=r.cat;}
      html+=row(key,r);
    }
    $('#list').innerHTML=html||'<p class="empty">没有匹配项，试试其他关键词或主题。</p>';
  }
  if(categories.length){
    $('.tools input').oninput=filter;
    $('.tools select').onchange=filter;
  }
  filter();
}
function chapter(key,r){
  const list=rows[key], n=list.indexOf(r);
  const prev=list[n-1], next=list[n+1];
  let text=r.body;
  if(key==='prompts') text='<div class="starter"><pre>'+esc(text)+'</pre><button class="copy" aria-label="复制提示词">复制提示词</button></div>';
  if(key==='decisions') text='<p>访谈选项　<strong>'+esc(r.choice)+'</strong></p><h2 class="group">对应操作规程</h2>'+
    row('sop',rows.sop.find(t=>t.id===r.section))+'<h2 class="group">执行入口与资料</h2><div>'+r.related+'</div>';
  reader.innerHTML='<article class="entry"><a class="up" href="#'+key+'">'+icon('right')+'返回'+labels[key]+'</a>'+
    '<div class="ref">'+r.id+(r.cat?'　'+esc(r.cat):'')+'</div><h1>'+esc(r.title)+'</h1><div class="article">'+text+'</div>'+
    '<div class="pager">'+(prev?'<a href="'+to(key,prev)+'">← 上一条 '+prev.id+'</a>':'<span></span>')+
    (next?'<a href="'+to(key,next)+'">下一条 '+next.id+' →</a>':'')+'</div></article>';
}
function menu(open){
  document.body.classList.toggle('open',open);
  $('#unfold').setAttribute('aria-expanded',String(open));
  $('#work').inert=open;
  if(open) $('#fold').focus();
}
function render(){
  clearTimeout(timer);
  $('#message').textContent='';
  const [route,id]=location.hash.slice(1).split('/');
  if(route==='content'){ $('#content').focus(); return; }
  const key=Object.hasOwn(labels,route)?route:'home';
  const r=rows[key]?.find(t=>t.id===id);
  menu(false);
  for(const a of document.querySelectorAll('nav a')){
    if(a.hash==='#'+key)a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  document.title=(r?.title||labels[key])+' | AI DevFlow 中文手册';
  $('.crumb strong').textContent=labels[key]+(r?' · '+r.id:'');
  $('#hello').hidden=key!=='home';
  reader.hidden=key==='home';
  if(r)chapter(key,r);
  else if(key!=='home')listPage(key);
  document.querySelectorAll('button.copy').forEach(b=>{
    if(!b.querySelector('svg'))b.insertAdjacentHTML('afterbegin',icon('copy'));
  });
  window.scrollTo(0,0);
  $('#content').focus({preventScroll:true});
}
function find(){
  const q=input.value.trim().toLowerCase();
  const hits=q?index.filter(e=>e.text.includes(q)).sort((a,b)=>Number(b.r.id.toLowerCase()===q)-Number(a.r.id.toLowerCase()===q)):
    index.filter(e=>['W01','P01','P22','Q37','Q220','Q223'].includes(e.r.id));
  $('#found').innerHTML='<p>'+(q?(hits.length?'找到 '+hits.length+' 条内容':'没有找到相关内容，请换个词。'):'常用入口')+'</p>'+
     hits.map(({key,r})=>row(key,r,true)).join('');
  $('#found').scrollTop=0;
}
function showSearch(){
  if(document.querySelector('dialog[open]'))return;
  menu(false);input.value='';find();search.showModal();input.focus();
}
$('#goSearch').onclick=showSearch;
$('#closeSearch').onclick=()=>search.close();
input.oninput=find;
input.onkeydown=e=>{
  if(e.isComposing)return;
  if(e.key==='Enter')$('#found a')?.click();
  if(e.key==='ArrowDown'){e.preventDefault();$('#found a')?.focus();}
};
$('#found').onclick=e=>{if(e.target.closest('a'))search.close();};
$('#found').onkeydown=e=>{
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){
    e.preventDefault();
    const t=e.target.closest('a');
    if(t)(e.key==='ArrowDown'?t.nextElementSibling:t.previousElementSibling?.matches('a')?t.previousElementSibling:input)?.focus();
  }
};
$('#fold').onclick=$('#veil').onclick=()=>{menu(false);$('#unfold').focus();};
$('#unfold').onclick=()=>menu(true);
$('#sidebar').onclick=e=>{if(e.target.closest('a'))menu(false);};
matchMedia('(max-width:810px)').onchange=()=>menu(false);
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&document.body.classList.contains('open'))$('#fold').click();
  if(e.isComposing||e.target.matches('input,textarea,select'))return;
  if(e.key==='/'||((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k')){e.preventDefault();showSearch();}
});
$('#printPage').onclick=()=>window.print();
$('#back').onclick=()=>window.scrollTo(0,0);
window.onscroll=()=>{$('#back').hidden=window.scrollY<540;};
let timer;
document.addEventListener('click',async e=>{
  const b=e.target.closest('.copy');
  if(!b)return;
  const text=b.previousElementSibling.textContent;
  try{
    await navigator.clipboard.writeText(text);
    clearTimeout(timer);
    $('#message').textContent='已复制';
    timer=setTimeout(()=>$('#message').textContent='',1700);
  }catch{
    const box=$('#manualCopy textarea');
    box.value=text;$('#manualCopy').showModal();box.focus();box.select();
  }
});
$('#manualCopy button').onclick=()=>$('#manualCopy').close();
window.addEventListener('hashchange',render);
render();
