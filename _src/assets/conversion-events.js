// Tracciamento di Kinesiologia Studio (incluso in tutte le pagine).
//  1. Statistiche di visita: Cloudflare Web Analytics, senza cookie né identificativi
//     (categoria "necessaria" del banner). Stesso token dell'app: nel pannello
//     Cloudflare si separano con il filtro Host.
//  2. Origine della visita: se l'URL ha gclid o utm_* (annunci Google) la visita è
//     "google / cpc"; altrimenti referrer o "sito / diretto". Resta in sessionStorage
//     e viene aggiunta come UTM a ogni link Calendly, così in Calendly ogni
//     prenotazione dice da dove viene (campi utm_* dell'invitato).
//  3. Conversioni Google Ads (solo se il tag è stato caricato dopo il consenso):
//     "chiama" al clic sul telefono; "prenota" quando Calendly conferma la
//     prenotazione (evento calendly.event_scheduled nel popup). Se il popup non è
//     disponibile il link si apre come prima e si conta il clic.
(function () {
  var ADS = 'AW-969285863';
  var LABELS = {
    chiama:  ADS + '/HL7pCIvAp-scEOfBmM4D',   // "Chiama - sito", 1 €
    prenota: ADS + '/zQe9CKf8nOscEOfBmM4D'    // "Prenota - sito", 90 €
  };
  var CALENDLY_DEFAULT = 'https://calendly.com/infokinesiologia/consulenza';
  var CF_TOKEN = '41707bf035604efe8dce0b233f7348a5';

  // ---- 1. statistiche di visita ----
  try {
    var cf = document.createElement('script');
    cf.defer = true;
    cf.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    cf.setAttribute('data-cf-beacon', JSON.stringify({ token: CF_TOKEN }));
    document.head.appendChild(cf);
  } catch (e) {}

  // ---- 2. origine della visita ----
  function qs(name) {
    var m = new RegExp('[?&]' + name + '=([^&#]*)').exec(location.search);
    return m ? decodeURIComponent(m[1].replace(/\+/g, ' ')) : '';
  }
  var pagina = location.pathname.replace(/^\//, '').replace(/\.html$/, '').replace(/\/index$/, '').replace(/\/$/, '') || 'home';
  pagina = pagina.replace(/\//g, '-');

  var origine = null;
  try { origine = JSON.parse(sessionStorage.getItem('ks_origine') || 'null'); } catch (e) {}
  if (qs('gclid') || qs('utm_source')) {
    origine = {
      utm_source:   qs('utm_source')   || 'google',
      utm_medium:   qs('utm_medium')   || 'cpc',
      utm_campaign: qs('utm_campaign') || 'ks-modena',
      utm_term:     qs('utm_term')     || '',
      utm_content:  qs('utm_content')  || pagina
    };
  } else if (!origine) {
    var ref = document.referrer ? document.referrer.replace(/^https?:\/\//, '').split('/')[0].replace(/^www\./, '') : '';
    var interno = !ref || ref === location.hostname.replace(/^www\./, '');
    origine = {
      utm_source:   interno ? 'sito' : ref,
      utm_medium:   interno ? 'diretto' : 'referral',
      utm_campaign: 'sito',
      utm_term:     '',
      utm_content:  pagina
    };
  }
  try { sessionStorage.setItem('ks_origine', JSON.stringify(origine)); } catch (e) {}

  function urlCalendly(base) {
    var u = (base || CALENDLY_DEFAULT).split('#')[0];
    if (u.indexOf('utm_') !== -1) return u;
    var p = {
      utm_source: origine.utm_source, utm_medium: origine.utm_medium,
      utm_campaign: origine.utm_campaign, utm_content: origine.utm_content,
      utm_term: origine.utm_term || pagina
    };
    var q = [];
    for (var k in p) if (p[k]) q.push(k + '=' + encodeURIComponent(p[k]));
    return u + (u.indexOf('?') === -1 ? '?' : '&') + q.join('&');
  }

  function aggiornaLink() {
    var as = document.querySelectorAll('a[href*="calendly.com"]');
    for (var i = 0; i < as.length; i++) {
      var h = as[i].getAttribute('href') || '';
      if (h.indexOf('utm_') === -1) as[i].setAttribute('href', urlCalendly(h));
    }
  }

  // ---- 3. conversioni Google Ads ----
  function inviaConversione(tipo) {
    var label = LABELS[tipo];
    if (!label || !window.gtag) return;
    gtag('event', 'conversion', { send_to: label, value: tipo === 'prenota' ? 90.0 : 1.0, currency: 'EUR' });
  }

  var popupPronto = false;
  // Chiamata dagli onclick delle pagine e dal listener del layout.
  window.trackConversion = function (tipo) {
    if (tipo === 'prenota' && popupPronto) return true; // la prenotazione vera arriva da Calendly
    inviaConversione(tipo);
    return true;
  };

  // Widget Calendly: caricato dopo qualche secondo (non pesa sul primo rendering)
  function caricaCalendly() {
    if (window.Calendly || document.getElementById('ks-calendly-js')) return;
    var css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = 'https://assets.calendly.com/assets/external/widget.css';
    document.head.appendChild(css);
    var js = document.createElement('script');
    js.id = 'ks-calendly-js';
    js.async = true;
    js.src = 'https://assets.calendly.com/assets/external/widget.js';
    js.onload = function () { popupPronto = !!(window.Calendly && window.Calendly.initPopupWidget); };
    document.head.appendChild(js);
  }

  // Clic su un link Calendly: popup sulla pagina (così sentiamo la conferma);
  // se il widget non è pronto, il link si apre come prima.
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href*="calendly.com"]') : null;
    if (!a || !popupPronto) return;
    if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    var u = urlCalendly(a.getAttribute('href'));
    if (u.indexOf('hide_gdpr_banner') === -1) u += '&hide_gdpr_banner=1';
    if (u.indexOf('primary_color') === -1) u += '&primary_color=2f5d51';
    try { window.Calendly.initPopupWidget({ url: u }); }
    catch (err) { window.open(a.href, '_blank', 'noopener'); }
  }, true);

  // Conferma di Calendly = prenotazione vera
  window.addEventListener('message', function (e) {
    if (!/\.calendly\.com$|^https:\/\/calendly\.com$/.test(e.origin || '')) return;
    var d = e.data || {};
    if (d.event === 'calendly.event_scheduled') {
      inviaConversione('prenota');
      if (window.fbq) { try { fbq('track', 'Schedule'); } catch (err) {} }
    }
  });

  function avvia() {
    aggiornaLink();
    setTimeout(caricaCalendly, 2500);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avvia);
  else avvia();
})();
