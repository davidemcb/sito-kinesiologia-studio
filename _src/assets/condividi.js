/* Condividi: pulsante su ogni pagina e sotto ogni video.
   Un solo file, con il suo stile dentro: basta includerlo prima di </body>. */
(function(){
  if(window.__condividi) return; window.__condividi=true;
  var d=document;

  var css=''+
  '.cv-fab{position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom));z-index:40;display:inline-flex;align-items:center;gap:8px;'+
    'padding:11px 16px;border:0;border-radius:999px;background:#2F5D51;color:#fff;font:600 15px/1 "Instrument Sans",-apple-system,"Segoe UI",sans-serif;'+
    'box-shadow:0 6px 20px rgba(20,30,26,.28);cursor:pointer;-webkit-tap-highlight-color:transparent}'+
  '.cv-fab:hover{background:#24493F}.cv-fab svg,.cv-vbtn svg{width:18px;height:18px;flex:none}'+
  '.cv-vbtn{display:inline-flex;align-items:center;justify-content:center;gap:7px;margin:10px auto 0;padding:9px 14px;border:1.5px solid #2F5D51;border-radius:999px;'+
    'background:transparent;color:#2F5D51;font:600 14px/1 "Instrument Sans",-apple-system,"Segoe UI",sans-serif;cursor:pointer}'+
  '.cv-vbtn:hover{background:#2F5D51;color:#fff}.cv-vwrap{display:flex;justify-content:center}'+
  '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .cv-vbtn{border-color:#8FC0AE;color:#8FC0AE}:root:not([data-theme="light"]) .cv-vbtn:hover{background:#8FC0AE;color:#12201c}}'+
  '.cv-ov{position:fixed;inset:0;z-index:1000;background:rgba(15,22,19,.55);display:flex;align-items:flex-end;justify-content:center;opacity:0;transition:opacity .18s}'+
  '.cv-ov.on{opacity:1}'+
  '.cv-sh{width:100%;max-width:440px;background:#fff;color:#22302B;border-radius:20px 20px 0 0;padding:18px 18px calc(18px + env(safe-area-inset-bottom));'+
    'font:400 15px/1.45 "Instrument Sans",-apple-system,"Segoe UI",sans-serif;transform:translateY(24px);transition:transform .2s;box-shadow:0 -10px 40px rgba(0,0,0,.25)}'+
  '.cv-ov.on .cv-sh{transform:none}'+
  '@media (min-width:600px){.cv-ov{align-items:center}.cv-sh{border-radius:20px}}'+
  '.cv-top{display:flex;align-items:flex-start;gap:12px;margin-bottom:14px}'+
  '.cv-top b{display:block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#2F5D51;margin-bottom:3px}'+
  '.cv-top p{margin:0;font-weight:600;font-size:16px;line-height:1.3}'+
  '.cv-x{margin-left:auto;flex:none;width:36px;height:36px;border:0;border-radius:50%;background:#ECEDE3;color:#22302B;font-size:20px;line-height:1;cursor:pointer}'+
  '.cv-link{display:flex;align-items:center;gap:8px;background:#F4F3EC;border:1px solid #DDE0D2;border-radius:12px;padding:6px 6px 6px 12px;margin-bottom:8px}'+
  '.cv-link span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:13px;color:#5C6B64}'+
  '.cv-link button{flex:none;border:0;border-radius:9px;background:#2F5D51;color:#fff;font:600 14px/1 inherit;font-family:inherit;padding:11px 14px;cursor:pointer}'+
  '.cv-link button.ok{background:#C98632}'+
  '.cv-nota{margin:0 0 14px;font-size:13px;color:#5C6B64}'+
  '.cv-gr{display:grid;grid-template-columns:1fr 1fr;gap:8px}'+
  '.cv-gr a,.cv-gr button{display:flex;align-items:center;justify-content:center;gap:8px;min-height:46px;border:1.5px solid #DDE0D2;border-radius:12px;background:#fff;'+
    'color:#22302B;font:600 15px/1.2 inherit;font-family:inherit;text-decoration:none;cursor:pointer;padding:8px 10px;text-align:center}'+
  '.cv-gr a:hover,.cv-gr button:hover{border-color:#2F5D51}.cv-gr svg{width:20px;height:20px;flex:none}'+
  '.cv-gr .cv-wide{grid-column:1/-1}.cv-gr button[disabled]{opacity:.6;cursor:default}'+
  '.cv-gr .cv-file{background:#2F5D51;border-color:#2F5D51;color:#fff}'+
  '@media print{.cv-fab,.cv-vwrap{display:none}}';
  var st=d.createElement('style'); st.textContent=css; d.head.appendChild(st);

  var ICO={
    cond:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M16 6l-4-4-4 4"/><path d="M12 2v13"/></svg>',
    wa:'<svg viewBox="0 0 24 24" fill="#25D366" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3z"/></svg>',
    fb:'<svg viewBox="0 0 24 24" fill="#1877F2" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.600 9.900v-7H7.900V12h2.500V9.800c0-2.500 1.500-3.900 3.800-3.900 1.100 0 2.200.2 2.200.2v2.500h-1.200c-1.200 0-1.600.8-1.600 1.600V12h2.800l-.4 2.900h-2.300v7A10 10 0 0 0 22 12z"/></svg>',
    piu:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/></svg>',
    video:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="13" height="14" rx="2"/><path d="M16 10l5-3v10l-5-3"/></svg>'
  };

  function paginaUrl(){
    var c=d.querySelector('link[rel="canonical"]');
    return (c&&c.href)||location.href.split('#')[0].split('?')[0];
  }
  function paginaTitolo(){
    var og=d.querySelector('meta[property="og:title"]');
    var t=(og&&og.content)||d.title||'';
    return t.replace(/\s+[—–|-]\s+Kinesiologia Studio.*$/,'').trim();
  }
  function copia(testo,fatto){
    function vecchia(){
      var a=d.createElement('textarea'); a.value=testo; a.setAttribute('readonly',''); a.style.cssText='position:fixed;opacity:0';
      d.body.appendChild(a); a.select(); try{ if(d.execCommand('copy')) fatto(); }catch(e){} d.body.removeChild(a);
    }
    if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(testo).then(fatto,vecchia); else vecchia();
  }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

  var aperto=null;
  function chiudi(){
    if(!aperto) return;
    var ov=aperto.ov, torna=aperto.torna; aperto=null;
    ov.classList.remove('on'); setTimeout(function(){ ov.remove(); },200);
    d.removeEventListener('keydown',tasto);
    if(torna&&torna.focus) torna.focus();
  }
  function tasto(e){ if(e.key==='Escape') chiudi(); }

  /* o = {url, titolo, etichetta, video(src assoluto, facoltativo)} */
  function apri(o,da){
    chiudi();
    var testo=o.titolo+' · Kinesiologia Studio, Modena';
    var ov=d.createElement('div'); ov.className='cv-ov';
    var h='<div class="cv-sh" role="dialog" aria-modal="true" aria-label="Condividi">'+
      '<div class="cv-top"><div><b>'+esc(o.etichetta||'Condividi')+'</b><p>'+esc(o.titolo)+'</p></div><button type="button" class="cv-x" aria-label="Chiudi">×</button></div>'+
      '<div class="cv-link"><span>'+esc(o.url.replace(/^https?:\/\//,''))+'</span><button type="button" class="cv-copia">Copia link</button></div>'+
      '<p class="cv-nota">Per Instagram: copia il link, poi nella storia aggiungi l\'adesivo «Link» e incollalo. Va bene anche per la bio.</p>'+
      '<div class="cv-gr">'+
      '<a href="https://wa.me/?text='+encodeURIComponent(testo+' '+o.url)+'" target="_blank" rel="noopener">'+ICO.wa+'WhatsApp</a>'+
      '<a href="https://www.facebook.com/sharer/sharer.php?u='+encodeURIComponent(o.url)+'" target="_blank" rel="noopener">'+ICO.fb+'Facebook</a>'+
      (navigator.share?'<button type="button" class="cv-altro cv-wide">'+ICO.piu+'Altre app (Instagram, Messaggi, email…)</button>':'')+
      (o.video&&navigator.canShare?'<button type="button" class="cv-file cv-wide" disabled>'+ICO.video+'<span>Preparo il video…</span></button>':'')+
      '</div></div>';
    ov.innerHTML=h; d.body.appendChild(ov);
    aperto={ov:ov,torna:da};
    requestAnimationFrame(function(){ ov.classList.add('on'); });
    ov.addEventListener('click',function(e){ if(e.target===ov) chiudi(); });
    ov.querySelector('.cv-x').addEventListener('click',chiudi);
    d.addEventListener('keydown',tasto);
    var bc=ov.querySelector('.cv-copia');
    bc.addEventListener('click',function(){ copia(o.url,function(){ bc.classList.add('ok'); bc.textContent='Copiato ✓'; setTimeout(function(){ bc.classList.remove('ok'); bc.textContent='Copia link'; },2200); }); });
    bc.focus();
    var ba=ov.querySelector('.cv-altro');
    if(ba) ba.addEventListener('click',function(){ navigator.share({title:o.titolo,text:testo,url:o.url}).catch(function(){}); });

    /* Il file del video, da mandare direttamente a Instagram, WhatsApp, ecc. (dove il telefono lo permette) */
    var bf=ov.querySelector('.cv-file');
    if(bf){
      var et=bf.querySelector('span'), nome=(o.video.split('/').pop()||'video.mp4').split('?')[0];
      fetch(o.video).then(function(r){ if(!r.ok) throw 0; return r.blob(); }).then(function(b){
        var f=new File([b],nome,{type:'video/mp4'});
        if(!navigator.canShare({files:[f]})) throw 0;
        if(aperto&&aperto.ov!==ov) return;
        et.textContent='Invia il video (storia, reel, chat…)'; bf.disabled=false;
        bf.addEventListener('click',function(){ navigator.share({files:[f],title:o.titolo}).catch(function(){}); });
      }).catch(function(){ bf.remove(); });
    }
  }

  function avvia(){
    var url=paginaUrl(), titolo=paginaTitolo();

    /* 1) Pulsante "Condividi" su ogni pagina */
    var fab=d.createElement('button'); fab.type='button'; fab.className='cv-fab';
    fab.innerHTML=ICO.cond+'<span>Condividi</span>'; fab.setAttribute('aria-label','Condividi questa pagina');
    fab.addEventListener('click',function(){ apri({url:url,titolo:titolo,etichetta:'Condividi questa pagina'},fab); });
    d.body.appendChild(fab);
    /* se la pagina ha già una barra fissa in basso, il pulsante sta sopra */
    function posto(){
      var alt=0;
      d.querySelectorAll('.sticky-cta,.barra-fissa,[data-barra-fissa]').forEach(function(b){
        var s=getComputedStyle(b);
        if(s.position==='fixed'&&s.display!=='none'&&s.visibility!=='hidden'){ var r=b.getBoundingClientRect(); if(r.height&&r.bottom>=innerHeight-2) alt=Math.max(alt,r.height); }
      });
      fab.style.bottom=alt?(alt+12)+'px':'';
    }
    posto(); addEventListener('resize',posto); addEventListener('scroll',posto,{passive:true}); setTimeout(posto,800);

    /* 2) Pulsante sotto ogni video: link che apre la pagina direttamente su quel video */
    var video=d.querySelectorAll('video');
    Array.prototype.forEach.call(video,function(v,i){
      if(!v.id) v.id='video-'+(i+1);
      var nome=(v.getAttribute('aria-label')||'').replace(/^Video( recensione)?[^:]*:\s*/i,'').trim();
      var chi=v.parentNode.querySelector('.who');
      if(chi&&chi.textContent.trim()) nome=chi.textContent.trim();
      var tit=nome?('Video: '+nome+' · '+titolo):('Video · '+titolo);
      var s=v.querySelector('source'), src=v.currentSrc||v.getAttribute('src')||(s&&s.src)||'';
      if(src) src=new URL(src,location.href).href;
      var w=d.createElement('div'); w.className='cv-vwrap';
      var b=d.createElement('button'); b.type='button'; b.className='cv-vbtn'; b.innerHTML=ICO.cond+'<span>Condividi</span>'; b.setAttribute('aria-label','Condividi questo video'+(nome?': '+nome:''));
      b.addEventListener('click',function(){ apri({url:url+'#'+v.id,titolo:tit,etichetta:'Condividi questo video',video:src},b); });
      w.appendChild(b); v.insertAdjacentElement('afterend',w);
    });
    /* chi arriva con il link di un video ci viene portato sopra */
    var h=location.hash.slice(1);
    if(/^video-\d+$/.test(h)){
      var dest=d.getElementById(h);
      if(dest) setTimeout(function(){ dest.scrollIntoView({block:'center'}); },350);
    }
  }
  if(d.readyState==='loading') d.addEventListener('DOMContentLoaded',avvia); else avvia();
})();
