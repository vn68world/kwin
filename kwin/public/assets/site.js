document.addEventListener('DOMContentLoaded',()=>{const nav=document.querySelector('.main-nav');const toggle=document.querySelector('.menu-toggle');if(toggle&&nav){toggle.addEventListener('click',()=>{const open=nav.classList.toggle('is-open');toggle.setAttribute('aria-expanded',String(open));toggle.setAttribute('aria-label',open?'Đóng menu':'Mở menu');});const current=location.pathname.split('/').filter(Boolean).pop()||'index.html';nav.querySelectorAll('a').forEach(a=>{if(a.getAttribute('href')===current)a.setAttribute('aria-current','page');});}const backToTop=document.createElement('button');backToTop.className='back-to-top';backToTop.type='button';backToTop.setAttribute('aria-label','Về đầu trang');backToTop.title='Về đầu trang';backToTop.innerHTML='<span aria-hidden="true">↑</span>';document.body.append(backToTop);const updateBackToTop=()=>backToTop.classList.toggle('is-visible',window.scrollY>320);window.addEventListener('scroll',updateBackToTop,{passive:true});updateBackToTop();backToTop.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));});

document.addEventListener('DOMContentLoaded',function(){
  var carousel=document.querySelector('.blog-carousel');
  if(!carousel)return;
  var track=carousel.querySelector('.blog-carousel-track');
  var original=Array.prototype.slice.call(track.querySelectorAll('.blog-carousel-slide'));
  var count=original.length;
  if(!count)return;
  var pause=carousel.querySelector('.blog-carousel-pause');
  var reduceMotion=window.matchMedia('(prefers-reduced-motion: reduce)');
  var cloneCount=Math.min(count,3);
  var position=cloneCount;
  var moving=false;
  var queuedMoves=0;
  var paused=reduceMotion.matches;
  var autoplay;
  var fallback;
  var suppressClick=false;
  function cloneCard(card){
    var clone=card.cloneNode(true);
    clone.classList.add('blog-carousel-clone');
    clone.setAttribute('aria-hidden','true');
    clone.querySelectorAll('a,button').forEach(function(el){el.setAttribute('tabindex','-1');});
    return clone;
  }
  for(var before=count-cloneCount;before<count;before++)track.insertBefore(cloneCard(original[before]),original[0]);
  for(var after=0;after<cloneCount;after++)track.appendChild(cloneCard(original[after]));
  function stepSize(){return original[0].getBoundingClientRect().width+(parseFloat(getComputedStyle(track).columnGap)||18);}
  function paint(animate){
    track.style.transition=animate&&!reduceMotion.matches?'transform 420ms cubic-bezier(.22,.7,.2,1)':'none';
    track.style.transform='translate3d('+(-position*stepSize())+'px,0,0)';
  }
  function finish(){
    if(!moving)return;
    window.clearTimeout(fallback);
    if(position<cloneCount)position+=count;
    else if(position>=cloneCount+count)position-=count;
    paint(false);
    moving=false;
    if(queuedMoves){var direction=queuedMoves>0?1:-1;queuedMoves-=direction;move(direction);}
  }
  function move(direction){
    if(moving){queuedMoves+=direction;return;}
    moving=true;
    position=Math.max(0,Math.min(count+cloneCount*2-1,position+direction));
    paint(true);
    fallback=window.setTimeout(finish,reduceMotion.matches?40:650);
  }
  track.addEventListener('transitionend',function(event){if(event.target===track&&event.propertyName==='transform'&&moving)finish();});
  var touchStartX=null;
  track.addEventListener('touchstart',function(event){touchStartX=event.changedTouches[0].clientX;},{passive:true});
  track.addEventListener('touchend',function(event){if(touchStartX===null)return;var delta=event.changedTouches[0].clientX-touchStartX;touchStartX=null;if(Math.abs(delta)>45){suppressClick=true;move(delta<0?1:-1);window.setTimeout(function(){suppressClick=false;},400);}},{passive:true});
  track.addEventListener('click',function(event){if(suppressClick){event.preventDefault();event.stopPropagation();suppressClick=false;}},true);
  window.addEventListener('resize',function(){if(moving)finish();else paint(false);},{passive:true});
  function updatePause(){if(!pause)return;pause.textContent=paused?'▶':'Ⅱ';pause.setAttribute('aria-label',paused?'Tiếp tục tự động phát':'Tạm dừng tự động phát');pause.setAttribute('aria-pressed',String(paused));}
  var prev=carousel.querySelector('.blog-carousel-prev');
  var next=carousel.querySelector('.blog-carousel-next');
  if(prev)prev.addEventListener('click',function(){move(-1);});
  if(next)next.addEventListener('click',function(){move(1);});
  if(pause)pause.addEventListener('click',function(){paused=!paused;updatePause();});
  // Stop rotation when keyboard focus enters the carousel. Resume only on request.
  carousel.addEventListener('focusin',function(event){
    if(!carousel.contains(event.relatedTarget)&&event.target.matches(':focus-visible')){
      paused=true;updatePause();
    }
  });
  function onMotionChange(){
    if(reduceMotion.matches){paused=true;updatePause();}
  }
  if(reduceMotion.addEventListener)reduceMotion.addEventListener('change',onMotionChange);
  else if(reduceMotion.addListener)reduceMotion.addListener(onMotionChange);
  paint(false);
  autoplay=window.setInterval(function(){if(!paused&&!document.hidden)move(1);},4500);
  updatePause();
});

document.addEventListener('DOMContentLoaded',function(){
  var archive=document.querySelector('.blog-archive-grid');
  if(!archive)return;
  var cards=Array.prototype.slice.call(archive.querySelectorAll(':scope > .blog-post-card'));
  var pageSize=9;
  var pageCount=Math.ceil(cards.length/pageSize);
  if(pageCount<2)return;
  var pageParam=new URLSearchParams(window.location.search).get('page');
  var current=Math.min(pageCount,Math.max(1,parseInt(pageParam||'1',10)||1));
  var nav=document.createElement('nav');
  nav.className='blog-archive-pagination';
  nav.setAttribute('aria-label','Điều hướng trang bài viết');
  function goTo(page,updateUrl){
    current=Math.min(pageCount,Math.max(1,page));
    cards.forEach(function(card,index){card.hidden=index<((current-1)*pageSize)||index>=(current*pageSize);});
    nav.replaceChildren();
    function addButton(label,page,aria){
      var button=document.createElement('button');
      button.type='button';button.textContent=label;
      if(aria)button.setAttribute('aria-label',aria);
      if(page===current)button.setAttribute('aria-current','page');
      button.addEventListener('click',function(){goTo(page,true);});
      nav.appendChild(button);
    }
    if(current>1)addButton('‹',current-1,'Trang trước');
    for(var number=1;number<=pageCount;number++)addButton(String(number),number,'Trang '+number);
    if(current<pageCount)addButton('›',current+1,'Trang tiếp theo');
    if(updateUrl){var url=new URL(window.location.href);if(current===1)url.searchParams.delete('page');else url.searchParams.set('page',String(current));window.history.pushState({page:current},'',url);archive.scrollIntoView({behavior:'smooth',block:'start'});}
  }
  window.addEventListener('popstate',function(){var next=parseInt(new URLSearchParams(window.location.search).get('page')||'1',10)||1;goTo(next,false);});
  archive.after(nav);
  goTo(current,false);
});

// Open a collapsed FAQ when its table-of-contents link is followed.
document.addEventListener('DOMContentLoaded', function () {
  function revealFaq() {
    var id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    var target = id && document.getElementById(id);
    if (target && target.matches('details.faq-item')) {
      target.open = true;
      target.scrollIntoView({block: 'start'});
    }
  }
  document.addEventListener('click', function (event) {
    var link = event.target.closest('.article-toc a[href^="#"]');
    if (!link) return;
    var target = document.getElementById(link.getAttribute('href').slice(1));
    if (target && target.matches('details.faq-item')) target.open = true;
  });
  window.addEventListener('hashchange', revealFaq);
  revealFaq();
});
